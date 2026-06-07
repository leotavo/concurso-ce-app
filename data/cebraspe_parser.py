#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cebraspe_parser.py — extrai itens C/E de provas CEBRASPE (PDF) e converte
para o contrato items.json do app de estudo.

USO
---
  # URL direta (baixa automaticamente)
  python cebraspe_parser.py --url https://cdn.cebraspe.org.br/concursos/tcu_25_tefc/arquivos/108_TCUTEFC_CB1_01.pdf

  # Arquivo local
  python cebraspe_parser.py --pdf prova.pdf

  # Com gabarito HTML (quando o portal estiver aberto)
  python cebraspe_parser.py --pdf prova.pdf --gabarito-url https://security.cebraspe.org.br/.../GabaritoDefinitivo.../

  # Saída em arquivo
  python cebraspe_parser.py --pdf prova.pdf --out itens_tcu25tefc.json

SAÍDA (compatível com items.json do app)
-----------------------------------------
  [
    {
      "id":           "tcu25tefc-1",
      "bloco":        "Língua Portuguesa",   // null se não mapeado
      "key":          "C",                    // null se gabarito indisponível
      "subtopic":     null,
      "statement":    "Por meio do trecho...",
      "justification": null,
      "source": {
        "banca": "CEBRASPE",
        "concurso": "TCU_25_TEFC",
        "ano": 2025,
        "cargo": "TEFC",
        "caderno": "CB1"
      }
    }
  ]

REGRA DE OURO
-------------
Zero conteúdo de domínio fixo no código. O KEYWORD_BLOCO abaixo é só
mapeamento de palavras-chave → bloco canônico do edital TCU 2025.
Ajuste ou substitua conforme o concurso-alvo.
"""

import re
import sys
import json
import argparse
import urllib.request
import tempfile
import os

try:
    import pdfplumber
except ImportError:
    sys.exit("pdfplumber não encontrado. Execute: pip install pdfplumber")


# ── Mapeamento keyword → bloco canônico (TCU 2025 / editais Básicos+TI) ─────
# Ordem importa: primeiro match ganha. Coloque os mais específicos antes.
KEYWORD_BLOCO: list[tuple[list[str], str]] = [
    # TI — Segurança
    (["criptografi", "vpn", "firewall", "ids ", "ips ", "certificado digital",
      "ssl", "tls", "hash ", "autenticaç", "vulnerabilidad", "malware",
      "ransomware", "lgpd", "privacidade de dados", "cve", "exploit",
      "pentest", "zero-day", "phishing", "engenharia social"],
     "Segurança da Informação"),
    # TI — Redes / Infraestrutura
    (["tcp/ip", "tcp ", "udp ", "dns ", "dhcp", "http", "protocolo de rede",
      "roteador", "switch", "vlan", "ospf", "bgp ", "nat ", "qos",
      "cabeamento", "fibra ótica", "wireless", "wi-fi",
      "sistema operacional", "linux", "windows server", "kernel",
      "virtualização", "container", "docker", "hipervisor"],
     "Infraestrutura de TI"),
    # TI — Engenharia de Dados
    (["banco de dados", "sql ", "nosql", "normalização", "modelo relacional",
      "data warehouse", "data lake", "etl", "olap", "oltp", "hadoop",
      "spark ", "pipeline de dados", "modelo dimensional", "fato e dimensão"],
     "Engenharia de Dados"),
    # TI — Engenharia de Software
    (["engenharia de software", "metodologia ágil", "scrum", "kanban",
      "devops", "ci/cd", "git ", "api rest", "microserviço", "tdd",
      "uml", "diagrama de classe", "caso de uso", "requisito de software",
      "padrão de projeto", "mvc", "clean architecture"],
     "Engenharia de Software"),
    # TI — Inteligência Artificial
    (["inteligência artificial", "machine learning", "deep learning",
      "rede neural", "nlp", "processamento de linguagem", "modelo preditivo",
      "aprendizado supervisionado", "viés algorítmico", "llm"],
     "Inteligência Artificial"),
    # TI — Computação em Nuvem
    (["computação em nuvem", "cloud computing", "aws ", "azure ", "gcp ",
      "saas", "paas", "iaas", "serverless", "kubernetes", "escalabilidade",
      "elasticidade", "multicloud"],
     "Computação em Nuvem"),
    # TI — Gestão de TI
    (["cobit", "itil", "governança de ti", "cmmi", "iso 20000", "sla ",
      "indicador de ti", "portfólio de ti", "bsc ti"],
     "Gestão de TI"),
    # TI — Contratações de TI
    (["contratação de ti", "etp", "estudo técnico preliminar",
      "termo de referência", "in sgd", "in 94", "in seges",
      "lei 14.133", "pregão eletrônico de ti", "licitação de software"],
     "Contratações de TI"),
    # Básicos — Controle Externo / TCU
    (["tribunal de contas", "controle externo", "tomada de contas",
      "fiscalização de obras", "auditoria operacional", "denúncia ao tcu",
      "representação ao tcu", "ministro do tcu", "plenário do tcu",
      "regimento interno do tcu"],
     "Controle Externo"),
    # Básicos — Auditoria Governamental
    (["auditoria governamental", "auditoria interna", "nbasp",
      "controle interno", "matriz de risco", "achado de auditoria",
      "relatório de auditoria", "cfc ", "conselho federal de contabilidade"],
     "Auditoria Governamental"),
    # Básicos — Direito Constitucional
    (["constituição federal", "emenda constitucional", "cláusula pétrea",
      "direito fundamental", "poder constituinte", "controle de constitucionalidade",
      "ação direta de inconstitucionalidade", "adi", "habeas corpus",
      "mandado de segurança", "república federativa do brasil"],
     "Direito Constitucional"),
    # Básicos — Direito Administrativo
    (["ato administrativo", "poder de polícia", "licitação",
      "improbidade administrativa", "administração pública direta",
      "autarquia", "discricionariedade", "vinculado", "princípio da legalidade",
      "processo administrativo", "lei 9.784"],
     "Direito Administrativo"),
    # Básicos — AFO / Orçamento
    (["orçamento público", "loa", "ldo ", "ppa ", "empenho", "liquidação",
      "pagamento ", "receita pública", "despesa pública", "crédito adicional",
      "nota de empenho", "restos a pagar"],
     "AFO/Orçamento Público"),
    # Básicos — Administração Pública
    (["administração pública", "gestão pública", "servidor público",
      "cargo público", "eficiência administrativa", "descentralização",
      "desconcentração", "hierarquia administrativa"],
     "Administração Pública"),
    # Básicos — Língua Inglesa
    (["scholarship", "artificial intelligence pioneer", "university of bristol",
      "government funding", "master", "cohort", "tuition", "ai opportunities"],
     "Língua Inglesa"),
    # Básicos — Redação Oficial / Língua Portuguesa (último, mais genérico)
    (["redação oficial", "comunicação oficial", "pronome de tratamento",
      "ofício ", "memorando", "exposição de motivos"],
     "Língua Portuguesa"),
]


def _map_bloco(statement: str) -> str | None:
    """Retorna o bloco canônico do item, ou None se não mapeado."""
    s = statement.lower()
    for keywords, bloco in KEYWORD_BLOCO:
        if any(kw.lower() in s for kw in keywords):
            return bloco
    return None


# ── Padrões para limpeza de boundary (command text vazando no final) ─────────
_BOUNDARY_RE = re.compile(
    r'\s*(?:julgue os|com base n[ao]|a respeito d[eo]|acerca d[eo]|'
    r'tendo em vist|considerando|no que se refer|em relação a[o]?|'
    r'quanto a[o]?|de acordo com|segundo o|com fundamento|'
    r'tendo como referênci|à luz d[ao]|internet:?\s*<|'
    r'disponível em|com adaptaç).+$',
    re.IGNORECASE | re.DOTALL,
)

_REF_RE = re.compile(
    r'\s*(?:belo horizonte|são paulo|brasília|editora|fórum|livraria|'
    r'in:|organizado por|coord\.|org\.|p\.\s*\d|isbn|'
    r'\(com adapta|\(adaptad).+$',
    re.IGNORECASE | re.DOTALL,
)


def _clean_statement(raw: str) -> str:
    """Remove command text e referências bibliográficas que vazam no enunciado."""
    s = re.sub(r'\s+', ' ', raw).strip()
    s = _BOUNDARY_RE.sub('', s).strip()
    s = _REF_RE.sub('', s).strip()
    # remove pontuação solta no final
    s = re.sub(r'[,;]\s*$', '.', s)
    return s


# ── Extração coluna-aware (PDF CEBRASPE usa 2 colunas) ───────────────────────
def _extract_text(pdf_path: str) -> str:
    """Extrai texto de todas as páginas, respeitando layout de 2 colunas."""
    parts = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            w, h = page.width, page.height
            margin_top = 55   # pula cabeçalho CEBRASPE
            left  = page.crop((0,    margin_top, w / 2, h)).extract_text(x_tolerance=2) or ""
            right = page.crop((w / 2, margin_top, w,    h)).extract_text(x_tolerance=2) or ""
            parts.append(left + "\n" + right)
    return "\n".join(parts)


# ── Parser principal ──────────────────────────────────────────────────────────
_ITEM_RE = re.compile(
    r'(?m)^(\d{1,3})\s+((?:.+\n?)+?)(?=^\d{1,3}\s|\Z)',
    re.MULTILINE,
)

# Padrões para descartar linhas que não são enunciados
_SKIP_RE = re.compile(
    r'gabarito|internet:|adaptad[oa]|com adapta|belo horizonte|fórum|'
    r'editora|organizado|concurso público|tribunal de contas|cebraspe|'
    r'folha de respostas|caderno de provas|espaço livre|'
    r'provas objetivas|conhecimentos',
    re.IGNORECASE,
)


def parse_items(pdf_path: str, slug: str, banca: str = "CEBRASPE",
                ano: int | None = None, cargo: str | None = None,
                caderno: str | None = None) -> list[dict]:
    """
    Extrai itens C/E de uma prova CEBRASPE em PDF.

    Parâmetros
    ----------
    pdf_path : caminho local para o PDF da prova
    slug     : identificador do concurso, ex.: "tcu25tefc" (prefixo dos IDs)
    banca    : nome da banca (default "CEBRASPE")
    ano      : ano do concurso (int)
    cargo    : cargo, ex.: "TEFC", "AUFC"
    caderno  : código do caderno, ex.: "CB1"

    Retorna
    -------
    Lista de dicts no contrato items.json do app (com campo "source" extra).
    """
    text = _extract_text(pdf_path)

    items = []
    for m in _ITEM_RE.finditer(text):
        num  = int(m.group(1))
        raw  = m.group(2)

        # descarta se parece cabeçalho / instrução
        if _SKIP_RE.search(raw[:120]):
            continue
        # descarta números fora do range de uma prova normal
        if num < 1 or num > 120:
            continue

        stmt = _clean_statement(raw)

        # descarta enunciados muito curtos (provavelmente lixo de layout)
        if len(stmt) < 45:
            continue

        # descarta texto garbled: muitas "palavras" com ≤2 chars seguidas
        words = stmt.split()
        short = sum(1 for w in words if len(re.sub(r'[^a-záéíóúãõâêôç]', '', w.lower())) <= 2)
        if len(words) > 10 and short / len(words) > 0.45:
            continue

        items.append({
            "id":           f"{slug}-{num}",
            "bloco":        _map_bloco(stmt),
            "key":          None,   # gabarito não disponível em PDF; injetar depois
            "subtopic":     None,
            "statement":    stmt,
            "justification": None,
            "source": {
                "banca":    banca,
                "concurso": slug.upper(),
                "ano":      ano,
                "cargo":    cargo,
                "caderno":  caderno,
            },
        })

    return items


# ── Injeção de gabarito (quando disponível) ───────────────────────────────────
def inject_gabarito(items: list[dict], gabarito: dict[int, str]) -> list[dict]:
    """
    gabarito: {1: "C", 2: "E", ...}  (item number → "C" | "E")
    Atualiza o campo "key" in-place.
    """
    # extrai número do slug ex.: "tcu25tefc-7" → 7
    num_re = re.compile(r'-(\d+)$')
    for item in items:
        m = num_re.search(item["id"])
        if m:
            n = int(m.group(1))
            if n in gabarito:
                item["key"] = gabarito[n]
    return items


def parse_gabarito_text(text: str) -> dict[int, str]:
    """
    Parseia texto de gabarito CEBRASPE (HTML extraído ou texto plano).
    Formatos suportados:
      - "1 C  2 E  3 C ..."        (em linha)
      - "Item 1: C\nItem 2: E\n..."
      - Tabela HTML (td com número, td com C/E)
    """
    result: dict[int, str] = {}
    # padrão: número seguido de C ou E (com separadores variados)
    for m in re.finditer(r'\b(\d{1,3})\s*[:\-–]?\s*([CE])\b', text, re.IGNORECASE):
        n   = int(m.group(1))
        key = m.group(2).upper()
        if 1 <= n <= 120:
            result[n] = key
    return result


# ── Download de PDF ───────────────────────────────────────────────────────────
def download_pdf(url: str) -> str:
    """Baixa um PDF para um arquivo temporário e retorna o caminho."""
    suffix = ".pdf"
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    print(f"  Baixando {url} ...", file=sys.stderr)
    urllib.request.urlretrieve(url, path)
    print(f"  Salvo em {path}", file=sys.stderr)
    return path


# ── CLI ───────────────────────────────────────────────────────────────────────
def _infer_slug(url_or_path: str) -> str:
    """Tenta inferir slug do nome do arquivo ou URL."""
    name = os.path.basename(url_or_path).lower()
    # ex.: 108_TCUTEFC_CB1_01.pdf → tcu25tefc
    m = re.search(r'tcu[_\-]?(\d{2})[_\-]?(tefc|aufc|apofce)', name, re.IGNORECASE)
    if m:
        return f"tcu{m.group(1)}{m.group(2).lower()}"
    # fallback: usa o nome sem extensão, sanitizado
    return re.sub(r'[^a-z0-9]', '', name.replace('.pdf', ''))[:20] or "cebraspe"


def main():
    ap = argparse.ArgumentParser(
        description="Extrai itens C/E de provas CEBRASPE (PDF) → items.json")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--pdf",  help="Caminho local para o PDF da prova")
    src.add_argument("--url",  help="URL do PDF da prova no CDN CEBRASPE")
    ap.add_argument("--slug",  help="Prefixo dos IDs (ex.: tcu25tefc). Inferido se omitido.")
    ap.add_argument("--ano",   type=int, help="Ano do concurso")
    ap.add_argument("--cargo", help="Cargo (ex.: TEFC, AUFC)")
    ap.add_argument("--caderno", help="Código do caderno (ex.: CB1)")
    ap.add_argument("--gabarito-url",  help="URL HTML do portal de gabarito CEBRASPE")
    ap.add_argument("--gabarito-text", help="Arquivo texto com o gabarito (item: C/E)")
    ap.add_argument("--out",  default="-",
                    help="Arquivo JSON de saída (- = stdout)")
    ap.add_argument("--append-to", metavar="ITEMS_JSON",
                    help="Acrescenta ao items.json existente em vez de criar novo")
    args = ap.parse_args()

    # --- obtém PDF ---
    tmp_pdf = None
    if args.url:
        tmp_pdf = download_pdf(args.url)
        pdf_path = tmp_pdf
        source_id = args.url
    else:
        pdf_path = args.pdf
        source_id = args.pdf

    slug = args.slug or _infer_slug(source_id)

    print(f"  Parsing {pdf_path} (slug={slug}) ...", file=sys.stderr)

    items = parse_items(
        pdf_path, slug,
        ano=args.ano, cargo=args.cargo, caderno=args.caderno,
    )
    print(f"  {len(items)} itens extraídos.", file=sys.stderr)

    # --- gabarito opcional ---
    if args.gabarito_url:
        try:
            import urllib.request as _ur
            with _ur.urlopen(args.gabarito_url) as r:
                gab_text = r.read().decode("utf-8", errors="replace")
            gabarito = parse_gabarito_text(gab_text)
            print(f"  {len(gabarito)} gabaritos carregados da URL.", file=sys.stderr)
            inject_gabarito(items, gabarito)
        except Exception as e:
            print(f"  Aviso: gabarito URL falhou: {e}", file=sys.stderr)

    if args.gabarito_text:
        try:
            with open(args.gabarito_text, encoding="utf-8") as f:
                gab_text = f.read()
            gabarito = parse_gabarito_text(gab_text)
            print(f"  {len(gabarito)} gabaritos carregados do arquivo.", file=sys.stderr)
            inject_gabarito(items, gabarito)
        except Exception as e:
            print(f"  Aviso: gabarito arquivo falhou: {e}", file=sys.stderr)

    # --- append ao items.json existente ---
    if args.append_to:
        try:
            with open(args.append_to, encoding="utf-8") as f:
                existing = json.load(f)
            # evita duplicatas pelo id
            existing_ids = {it["id"] for it in existing}
            new_items = [it for it in items if it["id"] not in existing_ids]
            merged = existing + new_items
            print(f"  Adicionando {len(new_items)} novos itens ({len(existing)} existentes).",
                  file=sys.stderr)
            out_data = merged
        except FileNotFoundError:
            out_data = items
    else:
        out_data = items

    # --- saída ---
    out_json = json.dumps(out_data, ensure_ascii=False, indent=2)
    if args.out == "-":
        sys.stdout.reconfigure(encoding="utf-8")
        print(out_json)
    else:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out_json)
        print(f"  Salvo em {args.out}", file=sys.stderr)

    # --- limpeza ---
    if tmp_pdf and os.path.exists(tmp_pdf):
        os.unlink(tmp_pdf)


if __name__ == "__main__":
    main()
