#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
edital_monitor.py — monitora dados.gov.br e outras fontes públicas em busca
de novos editais dos órgãos-alvo (TCU, CGU, BACEN, etc.).

Fontes consultadas
------------------
1. dados.gov.br  — CKAN API, grupo "dados-de-concursos-publicos"
2. PCI Concursos — feed de vagas (scraping simples de texto)

USO
---
  # Verificação pontual (imprime no terminal)
  python edital_monitor.py

  # Salva estado entre execuções (detecta novos)
  python edital_monitor.py --state edital_state.json

  # Filtra órgãos específicos
  python edital_monitor.py --orgaos TCU BACEN CGU

  # Saída JSON (para integração com scripts)
  python edital_monitor.py --json

SAÍDA
-----
  Quando um edital novo é detectado (não visto no --state anterior),
  imprime/retorna:
    {
      "novo": true,
      "orgao": "TCU",
      "titulo": "Concurso público TCU 2026 — AUFC",
      "url": "https://...",
      "data": "2026-05-12",
      "fonte": "dados.gov.br"
    }

INTEGRAÇÃO
----------
  Pode ser agendado via Windows Task Scheduler ou cron:
    python edital_monitor.py --state .remember/edital_state.json --json >> .remember/edital_log.jsonl
"""

import re
import sys
import json
import argparse
import urllib.request
import urllib.parse
from datetime import datetime, date

# ── Órgãos-alvo e aliases ─────────────────────────────────────────────────────
ORGAOS_ALVO: dict[str, list[str]] = {
    "TCU":   ["tribunal de contas da união", "tcu", "aufc", "tefc", "atstp"],
    "CGU":   ["controladoria-geral da união", "cgu", "auditor federal", "cci"],
    "BACEN": ["banco central do brasil", "bacen", "analista do banco central"],
    "ANVISA":["agência nacional de vigilância sanitária", "anvisa"],
    "SEFAZ": ["sefaz", "secretaria da fazenda"],
}

# ── PCI Concursos — páginas por órgão (HTML estático) ────────────────────────
# URLs das páginas de concurso por órgão no PCI Concursos
PCI_ORGAO_URLS: dict[str, list[str]] = {
    "TCU":   ["https://www.pciconcursos.com.br/concursos/tcu",
              "https://www.pciconcursos.com.br/provas/tcu"],
    "CGU":   ["https://www.pciconcursos.com.br/concursos/cgu-controladoria-geral-da-uniao",
              "https://www.pciconcursos.com.br/provas/cgu"],
    "BACEN": ["https://www.pciconcursos.com.br/concursos/bacen-banco-central-do-brasil",
              "https://www.pciconcursos.com.br/provas/bacen"],
    "ANVISA":["https://www.pciconcursos.com.br/concursos/anvisa"],
    "SEFAZ": ["https://www.pciconcursos.com.br/concursos/sefaz"],
}

PCI_PREVISTOS = "https://www.pciconcursos.com.br/previstos/"

_UA = {"User-Agent": "Mozilla/5.0 (compatible; edital-monitor/1.0)"}


def _fetch_html(url: str, timeout: int = 12) -> str | None:
    try:
        req = urllib.request.Request(url, headers=_UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"  [fetch] Aviso ({url[:60]}...): {e}", file=sys.stderr)
        return None


def search_pci(orgaos: list[str]) -> list[dict]:
    """
    Busca concursos abertos/previstos no PCI Concursos por órgão.
    Usa páginas estáticas por órgão + página 'previstos'.
    """
    results: list[dict] = []
    seen:    set[str]   = set()

    # página de previstos (contém TCU, CGU, BACEN frequentemente)
    html = _fetch_html(PCI_PREVISTOS)
    if html:
        for m in re.finditer(
            r'<a[^>]+href="(https?://[^"]*pciconcursos[^"]*)"[^>]*>([^<]{15,120})</a>',
            html, re.IGNORECASE
        ):
            link  = m.group(1)
            title = re.sub(r'\s+', ' ', m.group(2)).strip()
            if link in seen:
                continue
            combined = title.lower()
            orgao_id = None
            for key, aliases in ORGAOS_ALVO.items():
                if key not in orgaos:
                    continue
                if any(re.search(r'\b' + re.escape(a) + r'\b', combined) for a in aliases):
                    orgao_id = key
                    break
            if not orgao_id:
                continue
            seen.add(link)
            results.append({
                "orgao":  orgao_id,
                "titulo": title,
                "url":    link,
                "data":   date.today().isoformat(),
                "fonte":  "PCI Concursos / Previstos",
                "id":     link,
            })

    # páginas específicas por órgão
    for orgao in orgaos:
        for url in PCI_ORGAO_URLS.get(orgao, []):
            html = _fetch_html(url)
            if not html:
                continue
            # extrai vagas/edital mencionados na página
            hits = re.findall(
                r'<(?:h[1-4]|p|li)[^>]*>([^<]{20,200}(?:vaga|edital|concurso|inscri)[^<]{0,100})</(?:h[1-4]|p|li)>',
                html, re.IGNORECASE
            )
            for hit in hits[:5]:
                text  = re.sub(r'\s+', ' ', hit).strip()
                uid   = f"pci-{orgao}-{hash(text) & 0xFFFFFF}"
                if uid in seen:
                    continue
                seen.add(uid)
                results.append({
                    "orgao":  orgao,
                    "titulo": text[:120],
                    "url":    url,
                    "data":   date.today().isoformat(),
                    "fonte":  "PCI Concursos",
                    "id":     uid,
                })

    return results


# ── CEBRASPE — monitor de novos concursos ────────────────────────────────────
CEBRASPE_CONCURSOS = "https://www.cebraspe.org.br/concursos"

_CEBRASPE_ORGAOS = {
    "TCU":   ["tcu", "tribunal de contas"],
    "CGU":   ["cgu", "controladoria"],
    "BACEN": ["bacen", "banco central"],
    "ANVISA":["anvisa"],
    "SEFAZ": ["sefaz"],
}


def search_cebraspe(orgaos: list[str]) -> list[dict]:
    """
    Monitora a página de concursos do CEBRASPE buscando slugs dos órgãos-alvo.
    O CEBRASPE usa slugs como 'tcu_25_aufc' nos hrefs internos.
    """
    html = _fetch_html(CEBRASPE_CONCURSOS)
    if not html:
        return []

    results: list[dict] = []
    seen:    set[str]   = set()

    # padrão de href: /concursos/tcu_26_aufc  ou  /concursos/cgu_26_cgsti
    for m in re.finditer(
        r'href=["\'](?:https?://[^"\']*cebraspe[^"\']*)?/concursos/([a-z0-9_]+)["\']',
        html, re.IGNORECASE
    ):
        slug  = m.group(1).lower()
        if slug in seen:
            continue

        orgao_id = None
        for key in orgaos:
            if any(a in slug for a in _CEBRASPE_ORGAOS.get(key, [key.lower()])):
                orgao_id = key
                break
        if not orgao_id:
            continue

        seen.add(slug)
        results.append({
            "orgao":  orgao_id,
            "titulo": f"CEBRASPE: {slug.upper()}",
            "url":    f"https://www.cebraspe.org.br/concursos/{slug}",
            "data":   date.today().isoformat(),
            "fonte":  "CEBRASPE",
            "id":     f"cebraspe-{slug}",
        })

    return results


# ── dados.gov.br — nova API REST (requer token; graceful skip) ────────────────
# Endpoint: GET https://dados.gov.br/dados/api/publico/conjuntos-dados?q=concurso
# Auth: token via https://dados.gov.br/dados/conteudo/como-acessar-a-api...
# Status: token obrigatório para leitura → deixado como extensão futura.
def search_dados_gov(orgaos: list[str], token: str | None = None) -> list[dict]:
    """
    Busca na API do Portal de Dados Abertos (dados.gov.br).
    Requer token de acesso (gerado em dados.gov.br).
    Passa token via argumento --dados-token ou var de ambiente DADOS_GOV_TOKEN.
    """
    if not token:
        print("  [dados.gov.br] Token não fornecido; pulando.", file=sys.stderr)
        return []

    headers = {**_UA, "Authorization": f"Bearer {token}"}
    results: list[dict] = []
    seen: set[str] = set()

    for orgao in orgaos:
        q = urllib.parse.urlencode({"q": f"concurso {orgao}", "pagina": 1, "tamanhoPagina": 10})
        url = f"https://dados.gov.br/dados/api/publico/conjuntos-dados?{q}"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read().decode("utf-8"))
        except Exception as e:
            print(f"  [dados.gov.br] Aviso ({orgao}): {e}", file=sys.stderr)
            continue

        for item in data.get("data", []):
            pid   = str(item.get("id", ""))
            title = item.get("titulo", "")
            if pid in seen or not title:
                continue
            seen.add(pid)
            combined = (title + " " + (item.get("descricao") or "")).lower()
            if not re.search(r'concurso|edital|vaga', combined, re.I):
                continue
            results.append({
                "orgao":  orgao,
                "titulo": title,
                "url":    f"https://dados.gov.br/dados/conjuntos-dados/{item.get('slug', pid)}",
                "data":   (item.get("dataAtualizacao") or "")[:10] or date.today().isoformat(),
                "fonte":  "dados.gov.br",
                "id":     pid,
            })

    return results


# ── Estado persistido (detecta novidades) ────────────────────────────────────
def load_state(path: str) -> set[str]:
    """Carrega IDs já vistos de execuções anteriores."""
    try:
        with open(path, encoding="utf-8") as f:
            return set(json.load(f))
    except FileNotFoundError:
        return set()


def save_state(path: str, seen: set[str]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(sorted(seen), f, ensure_ascii=False, indent=2)


# ── CLI ───────────────────────────────────────────────────────────────────────
def main():
    ap = argparse.ArgumentParser(description="Monitor de editais de concurso público")
    ap.add_argument("--orgaos", nargs="+", default=list(ORGAOS_ALVO.keys()),
                    help="Órgãos a monitorar (default: todos)")
    ap.add_argument("--state", metavar="FILE",
                    help="Arquivo JSON de estado (detecta novidades entre execuções)")
    ap.add_argument("--json", action="store_true",
                    help="Saída em JSON (uma linha por resultado)")
    ap.add_argument("--fontes", nargs="+", default=["pci", "cebraspe"],
                    help="Fontes: pci, cebraspe, dados.gov.br")
    ap.add_argument("--dados-token", metavar="TOKEN",
                    help="Token Bearer para dados.gov.br (ou env DADOS_GOV_TOKEN)")
    args = ap.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    orgaos = [o.upper() for o in args.orgaos]
    seen   = load_state(args.state) if args.state else set()

    results: list[dict] = []

    if "pci" in args.fontes:
        print("  Consultando PCI Concursos...", file=sys.stderr)
        results += search_pci(orgaos)

    if "cebraspe" in args.fontes:
        print("  Consultando CEBRASPE...", file=sys.stderr)
        results += search_cebraspe(orgaos)

    if "dados.gov.br" in args.fontes:
        import os
        token = args.dados_token or os.environ.get("DADOS_GOV_TOKEN")
        print("  Consultando dados.gov.br...", file=sys.stderr)
        results += search_dados_gov(orgaos, token=token)

    # marca novidades
    new_ids: set[str] = set()
    for r in results:
        r["novo"] = r["id"] not in seen
        if r["novo"]:
            new_ids.add(r["id"])

    novidades = [r for r in results if r["novo"]]

    if args.json:
        for r in results:
            print(json.dumps(r, ensure_ascii=False))
    else:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        print(f"\n=== Monitor de Editais [{ts}] ===")
        print(f"Órgãos: {', '.join(orgaos)} | Fontes: {', '.join(args.fontes)}")
        print(f"Total encontrado: {len(results)} | Novidades: {len(novidades)}\n")

        if novidades:
            print("🔴 NOVIDADES DETECTADAS:")
            for r in novidades:
                print(f"  [{r['orgao']}] {r['titulo']}")
                print(f"  {r['url']}")
                print(f"  Data: {r['data']} | Fonte: {r['fonte']}\n")
        else:
            print("✅ Nenhuma novidade desde a última verificação.")

        if results and not novidades:
            print(f"\nÚltimos resultados ({len(results)}):")
            for r in results[:8]:
                status = "🆕" if r["novo"] else "  "
                print(f"  {status} [{r['orgao']:>5}] {r['titulo'][:70]} ({r['data']})")

    # persiste estado
    if args.state:
        all_seen = seen | {r["id"] for r in results}
        save_state(args.state, all_seen)
        print(f"\n  Estado salvo em {args.state} ({len(all_seen)} IDs)", file=sys.stderr)


if __name__ == "__main__":
    main()
