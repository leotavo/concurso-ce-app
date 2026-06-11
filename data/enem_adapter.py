#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
enem_adapter.py — busca questões da API pública enem.dev e converte para
o contrato items.json do app de estudo.

API: https://api.enem.dev/v1/exams/{year}/questions
     Documentação: https://docs.enem.dev
     Licença: GNU GPL-2.0
     Cobertura: 2009–2023, ~2700 questões, múltipla escolha (A-E)

CONVERSÃO ENEM → C/E
----------------------
Cada questão ENEM tem 5 alternativas (A-E). Geramos um item C/E por
alternativa:

  enunciado ENEM: "Qual o objetivo do texto?"
  alternativa A (correta): "Convencer o leitor a mudar de opinião."

  → item C/E gerado:
      statement: "[Questão N – ENEM 2023 / linguagens]
                  A alternativa correta para a questão é a letra A:
                  'Convencer o leitor a mudar de opinião.'"
      key: "C"

  alternativa B (errada): "Informar o leitor sobre um evento."
  → item C/E:
      statement: "[Questão N – ENEM 2023 / linguagens]
                  A alternativa B é a resposta correta para a questão:
                  'Informar o leitor sobre um evento.'"
      key: "E"

Esse formato permite usar o runner APRENDER/VERIFICAR existente sem
nenhuma alteração no app. A limitação é que cada questão ENEM gera 5
itens C/E — use `--max-alt 1` para gerar só o item da alternativa
correta (mais econômico; key sempre "C").

MAPEAMENTO DE DISCIPLINA → BLOCO
---------------------------------
As disciplinas do ENEM (linguagens, matematica, humanas, natureza) são
mapeadas para os blocos canônicos do edital TCU 2025. Ajuste
DISCIPLINA_BLOCO conforme o concurso-alvo.

USO
---
  # Busca as últimas 20 questões de linguagens (2023) → stdout
  python enem_adapter.py --ano 2023 --disciplina linguagens --limit 20

  # Busca e salva
  python enem_adapter.py --ano 2022 --ano 2023 --disciplina linguagens matematica --out enem_items.json

  # Acrescenta ao items.json existente (sem duplicatas)
  python enem_adapter.py --ano 2023 --disciplina linguagens --append-to app/data/items.json

  # Só alternativa correta por questão (--max-alt 1)
  python enem_adapter.py --ano 2023 --disciplina linguagens --max-alt 1 --out enem_items.json
"""

import re
import sys
import json
import time
import argparse
import urllib.request
import urllib.parse

# ── Mapeamento disciplina ENEM → bloco canônico do edital ─────────────────────
# Ajuste conforme o concurso-alvo. Para TCU 2025:
DISCIPLINA_BLOCO: dict[str, str | None] = {
    # ENEM disciplines
    "linguagens":  "Língua Portuguesa",
    "matematica":  "Raciocínio Analítico",     # proxy: mais próximo
    "humanas":     "Administração Pública",    # proxy: ciências humanas
    "natureza":    None,                        # sem bloco no TCU
    # Language overrides (enem.dev retorna language separado)
    "ingles":      "Língua Inglesa",
    "espanhol":    None,                        # não cobrado no TCU
}

# ── Endpoint ──────────────────────────────────────────────────────────────────
ENEM_BASE = "https://api.enem.dev/v1"
_UA = {"User-Agent": "Mozilla/5.0 (compatible; enem-adapter/1.0)"}


def fetch_questions(ano: int, limit: int = 50, offset: int = 0,
                    language: str | None = None,
                    max_retries: int = 4) -> dict:
    """
    GET /exams/{ano}/questions?limit=N&offset=N[&language=ingles]
    Retorna o dict completo da API (metadata + questions).
    Retry automático em HTTP 429 com backoff exponencial (5 s, 10 s, 20 s…).
    """
    params: dict = {"limit": limit, "offset": offset}
    if language:
        params["language"] = language

    qs  = urllib.parse.urlencode(params)
    url = f"{ENEM_BASE}/exams/{ano}/questions?{qs}"
    req = urllib.request.Request(url, headers=_UA)

    wait = 5  # segundos de espera inicial para 429
    for attempt in range(max_retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                print(f"  [enem.dev] Ano {ano} não encontrado (404).", file=sys.stderr)
                return {"metadata": {}, "questions": []}
            if e.code == 429 and attempt < max_retries:
                print(f"  [enem.dev] 429 Too Many Requests — aguardando {wait}s "
                      f"(tentativa {attempt+1}/{max_retries})...", file=sys.stderr)
                time.sleep(wait)
                wait *= 2  # backoff exponencial
                continue
            raise


def fetch_all_questions(ano: int, disciplina: str | None = None,
                        language: str | None = None,
                        max_questions: int = 500) -> list[dict]:
    """Busca todas as questões de um ano com paginação automática."""
    all_q: list[dict] = []
    offset = 0
    batch  = min(50, max_questions)

    while len(all_q) < max_questions:
        data = fetch_questions(ano, limit=batch, offset=offset, language=language)
        qs   = data.get("questions", [])
        if not qs:
            break

        # filtra por disciplina no client-side (a API não filtra)
        if disciplina:
            qs = [q for q in qs if (q.get("discipline") or "").lower() == disciplina.lower()]

        all_q.extend(qs)
        offset += batch

        meta = data.get("metadata", {})
        if not meta.get("hasMore", False):
            break

    return all_q[:max_questions]


# ── Conversão ENEM question → itens C/E ──────────────────────────────────────
def _bloco_from_q(q: dict) -> str | None:
    """Determina o bloco canônico a partir da questão ENEM."""
    lang = (q.get("language") or "").lower()
    disc = (q.get("discipline") or "").lower()
    # language tem precedência (especifica inglês vs português)
    if lang and lang in DISCIPLINA_BLOCO:
        return DISCIPLINA_BLOCO[lang]
    return DISCIPLINA_BLOCO.get(disc)


def _prefix(q: dict) -> str:
    """Gera prefixo de rastreabilidade: [Questão N – ENEM 2023 / linguagens]"""
    parts = [f"Questão {q.get('index', '?')} — ENEM {q.get('year', '?')}"]
    if disc := q.get("discipline"):
        parts.append(disc)
    if lang := q.get("language"):
        parts.append(lang)
    return "[" + " / ".join(parts) + "]"


def question_to_items(q: dict, slug_prefix: str = "enem",
                       max_alt: int = 5) -> list[dict]:
    """
    Converte uma questão ENEM (múltipla escolha) em até `max_alt` itens C/E.

    max_alt=5  → 1 item C (correta) + 4 itens E (erradas)
    max_alt=1  → só 1 item C (alternativa correta), sem itens E
    max_alt=2  → 1 C + 1 E (a primeira errada)
    """
    alts = q.get("alternatives", [])
    if not alts:
        return []

    correct  = next((a for a in alts if a.get("isCorrect")), None)
    wrong    = [a for a in alts if not a.get("isCorrect")]

    prefix   = _prefix(q)
    intro    = (q.get("alternativesIntroduction") or "").strip()
    bloco    = _bloco_from_q(q)
    ano      = q.get("year", 0)
    idx      = q.get("index", 0)
    disc     = q.get("discipline") or "enem"
    # sanitiza surrogates de URLs de imagem que a API pode retornar
    raw_ctx  = (q.get("context") or "").encode("utf-8", errors="replace").decode("utf-8")
    subtopic = raw_ctx[:80].replace("\n", " ").strip() or None

    items: list[dict] = []

    # ── item C: alternativa correta ──────────────────────────────────────────
    if correct and len(items) < max_alt:
        alt_text = (correct.get("text") or "").strip()
        if alt_text:
            stmt = (
                f"{prefix} "
                f"{'(' + intro + ') ' if intro else ''}"
                f"A alternativa correta é a letra {correct['letter']}: \"{alt_text}\"."
            )
            items.append({
                "id":          f"{slug_prefix}-{ano}-{idx}-{correct['letter'].lower()}",
                "bloco":       bloco,
                "key":         "C",
                "subtopic":    subtopic,
                "statement":   stmt,
                "justification": None,
                "source": {
                    "banca":    "INEP/ENEM",
                    "concurso": f"ENEM_{ano}",
                    "ano":       ano,
                    "cargo":    None,
                    "caderno":  disc,
                },
            })

    # ── itens E: alternativas erradas ────────────────────────────────────────
    for alt in wrong:
        if len(items) >= max_alt:
            break
        alt_text = (alt.get("text") or "").strip()
        if not alt_text:
            continue
        stmt = (
            f"{prefix} "
            f"{'(' + intro + ') ' if intro else ''}"
            f"A alternativa {alt['letter']} é a resposta correta para a questão: \"{alt_text}\"."
        )
        items.append({
            "id":          f"{slug_prefix}-{ano}-{idx}-{alt['letter'].lower()}",
            "bloco":       bloco,
            "key":         "E",
            "subtopic":    subtopic,
            "statement":   stmt,
            "justification": (
                f"Errado. A alternativa correta é a letra "
                f"{correct['letter'] if correct else '?'}: "
                f"\"{(correct.get('text') or '') if correct else ''}\""
            ),
            "source": {
                "banca":    "INEP/ENEM",
                "concurso": f"ENEM_{ano}",
                "ano":       ano,
                "cargo":    None,
                "caderno":  disc,
            },
        })

    return items


# ── CLI ───────────────────────────────────────────────────────────────────────
def main():
    ap = argparse.ArgumentParser(
        description="Busca questões ENEM (enem.dev) e converte para items.json")
    ap.add_argument("--ano", type=int, nargs="+", default=[2023],
                    help="Ano(s) do ENEM (ex.: 2022 2023)")
    ap.add_argument("--disciplina", nargs="+",
                    default=["linguagens"],
                    help="Disciplinas: linguagens matematica humanas natureza")
    ap.add_argument("--language",
                    help="Filtro de idioma (ingles ou espanhol)")
    ap.add_argument("--limit", type=int, default=60,
                    help="Máx de questões por ano/disciplina (default 60)")
    ap.add_argument("--max-alt", type=int, default=2,
                    help="Itens C/E por questão (1=só correto, 5=todos; default 2)")
    ap.add_argument("--out", default="-",
                    help="Arquivo JSON de saída (- = stdout)")
    ap.add_argument("--append-to", metavar="ITEMS_JSON",
                    help="Acrescenta ao items.json existente em vez de criar novo")
    ap.add_argument("--dry-run", action="store_true",
                    help="Mostra estatísticas sem salvar")
    ap.add_argument("--sleep", type=float, default=4.0, metavar="SEG",
                    help="Pausa (s) entre cada par (ano × disciplina) para evitar 429 "
                         "(default: 4.0)")
    args = ap.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")

    all_items: list[dict] = []
    combos = [(a, d) for a in args.ano for d in args.disciplina]
    for i, (ano, disc) in enumerate(combos):
        if i > 0 and args.sleep > 0:
            print(f"  [sleep] {args.sleep}s entre batches...", file=sys.stderr)
            time.sleep(args.sleep)
        lang = args.language if disc == "linguagens" else None
        print(f"  Buscando ENEM {ano} / {disc}{' ('+lang+')' if lang else ''} ...",
              file=sys.stderr)
        qs = fetch_all_questions(ano, disciplina=disc, language=lang,
                                 max_questions=args.limit)
        print(f"    {len(qs)} questões encontradas.", file=sys.stderr)
        for q in qs:
            all_items.extend(question_to_items(q, max_alt=args.max_alt))

    # Dedup INTERNO por id (causa-raiz dos 4 ids ENEM Q150 duplicados): a mesma
    # questão pode chegar 2x à conversão numa única execução (combos de disciplina
    # sobrepostos, ou a API retornando a questão repetida). O dedup do --append-to
    # só compara contra ids JÁ no arquivo, não contra os itens deste mesmo lote —
    # então duplicatas internas passavam. Colapsa aqui, preservando a 1ª ocorrência.
    seen_ids: set[str] = set()
    deduped: list[dict] = []
    for it in all_items:
        if it["id"] in seen_ids:
            continue
        seen_ids.add(it["id"])
        deduped.append(it)
    if len(deduped) != len(all_items):
        print(f"  [dedup] {len(all_items) - len(deduped)} item(ns) com id repetido "
              f"no lote — mantida a 1ª ocorrência.", file=sys.stderr)
    all_items = deduped

    print(f"\n  Total itens C/E gerados: {len(all_items)}", file=sys.stderr)

    # estatísticas de bloco
    from collections import Counter
    dist = Counter(it["bloco"] for it in all_items)
    for bloco, n in dist.most_common():
        print(f"    {n:>4}x  {bloco or '(sem bloco)'}", file=sys.stderr)

    if args.dry_run:
        print("  --dry-run: nada salvo.", file=sys.stderr)
        return

    # append ao items.json existente
    if args.append_to:
        try:
            with open(args.append_to, encoding="utf-8") as f:
                existing = json.load(f)
            existing_ids = {it["id"] for it in existing}
            new_items    = [it for it in all_items if it["id"] not in existing_ids]
            merged       = existing + new_items
            print(f"  +{len(new_items)} novos itens ({len(existing)} existentes → {len(merged)} total)",
                  file=sys.stderr)
            out_data = merged
        except FileNotFoundError:
            out_data = all_items
    else:
        out_data = all_items

    out_json = json.dumps(out_data, ensure_ascii=False, indent=2)
    # se --append-to foi usado e --out não foi explicitamente sobrescrito,
    # salva de volta no mesmo arquivo (comportamento esperado)
    out_path = args.append_to if (args.append_to and args.out == "-") else args.out
    if out_path == "-":
        print(out_json)
    else:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(out_json)
        print(f"  Salvo em {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
