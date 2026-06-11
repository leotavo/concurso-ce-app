#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
aufc_parser.py — parser dos itens REAIS da prova TCU 2025 AUFC TI (CEBRASPE),
com gabarito OFICIAL definitivo. Substitui a via itens_tcu25tefc.json, cuja
proveniência foi REFUTADA (era de outro exame — o inglês do caderno não bate).

ENTRADAS (texto extraído por `pdftotext -enc UTF-8` em _provas/):
  - p1_espec.txt : caderno específicos (área 01, AUFC TI), itens 101-200
  - p4_gab.txt   : gabarito oficial definitivo do caderno 001 (específicos)
  - p2_basic.txt : caderno básicos CB1, itens 1-100
  - p5_gab.txt   : gabarito oficial definitivo do caderno CB1

Cada item C/E real recebe `key` do GABARITO OFICIAL (ground truth — M-00).
Itens anulados (X) são descartados. Classificação por bloco via palavras-chave
do enunciado (heurística; revisável). ids: aufc25-NNN (sem colisão).

USO:
  python aufc_parser.py --caderno espec --dry-run      # relatório + amostra
  python aufc_parser.py --caderno espec --append-to items.json
"""

import argparse
import json
import re
import sys
import seed_common

PROVAS = "_provas"
CONCURSO = "TCU 2025 AUFC TI (CEBRASPE)"

# Classificação por palavra-chave (primeira que casar). Blocos = átomos do app.
CLASSIF = [
    (r"\bITIL\b|\bCOBIT\b|gerenciamento de servi|gest[aã]o de servi|scrum\b|kanban|"
     r"metodologias? [áa]geis|m[ée]todos? [áa]geis|\b[áa]geis\b|\b[áa]gil\b", "Gestão de TI"),
    (r"data warehouse|data lake|data mesh|\bETL\b|governan[çc]a de dados|\bSQL\b|"
     r"bancos? de dados|MongoDB|NoSQL|elasticsearch|\bParquet\b|PolyBase|"
     r"modelagem dimensional|data ?mart|business intelligence|\bBI\b", "Engenharia de Dados"),
    (r"PNL|linguagem natural|multiagente|aprendizado de m[aá]quina|rede neural|"
     r"intelig[êe]ncia artificial|machine learning|deep learning|\bLLM\b|generativ|"
     r"uso de IA|respons[áa]vel.{0,20}IA|[ée]tica.{0,20}\bIA\b", "Inteligência Artificial"),
    (r"contrata[çc]|\blicita[çc]|14\.133|IN SGD|\bSLA\b|fiscal do contrato|"
     r"termo de refer[êe]ncia|estudo t[ée]cnico preliminar", "Contratações de TI"),
    (r"\bnuvem\b|\bcloud\b|multicloud|\bS3\b|\bIaaS\b|\bPaaS\b|\bSaaS\b|serverless|"
     r"computa[çc][aã]o em nuvem", "Computação em Nuvem"),
    (r"firewall|\bIDS\b|\bIPS\b|criptografia|\bTLS\b|certificado digital|\bVPN\b|"
     r"seguran[çc]a da informa|ataque|malware|ISO ?27|autentica[çc]|\bMFA\b|"
     r"vulnerabilidade|\bSIEM\b|\bPKI\b", "Segurança da Informação"),
    (r"\bOSPF\b|\bBGP\b|\bVLAN\b|\bTCP\b|roteamento|\bswitch\b|\bDNS\b|\bDHCP\b|"
     r"infraestrutura|virtualiza[çc]|\bRAID\b|servidor|Linux|Windows Server|"
     r"\bcluster\b|backup|alta disponibilidade|data center", "Infraestrutura de TI"),
    (r"\bREST\b|\bJWT\b|microsservi|microservi|service mesh|\bAPI\b|CI/CD|pipeline|"
     r"\bJava\b|design pattern|kubernetes|cont[êe]iner|\bdocker\b|devsecops|devops|"
     r"github actions|grafana|versionamento|\bSOLID\b|\bCQRS\b|\bTDD\b|\bDDD\b|"
     r"orientado ao dom[íi]nio|teste de software|arquitetura de software",
     "Engenharia de Software"),
]


def read(path):
    with open(f"{PROVAS}/{path}", encoding="utf-8") as f:
        return f.read()


def parse_gabarito(txt):
    toks = txt.split()
    nums, keys, mode = [], [], None
    for t in toks:
        if t == "Item":
            mode = "n"; continue
        if t == "Gabarito":
            mode = "k"; continue
        if mode == "n" and re.fullmatch(r"\d{1,3}", t):
            nums.append(int(t))
        elif mode == "k" and t in ("C", "E", "X"):
            keys.append(t)
        elif mode == "k" and re.fullmatch(r"\d{1,3}", t):
            mode = "n"; nums.append(int(t))
    return dict(zip(nums, keys))


# Classificação dos BÁSICOS pelo HEADER de seção (questões legais/básicas não
# têm keyword de TI). Foco nos blocos de alto valor; Português/Inglês → None.
HEADER_CLASSIF = [
    (r"tribunais de contas|formas de controle|TCU.*TCE|controle externo|"
     r"controle parlamentar|fun[çc][aã]o de controle", "Controle Externo"),
    (r"auditoria governamental|tipos de auditoria|evid[êe]ncias de auditoria|"
     r"planejamento e (a )?execu[çc][aã]o da auditoria|instrumentos de fiscaliza",
     "Auditoria Governamental"),
    (r"poder constituinte|muta[çc][aã]o constitucional|organiza[çc][aã]o do Estado|"
     r"reparti[çc][aã]o de compet[êe]ncias|licen[çc]a-paternidade|direitos? (sociais|"
     r"fundamentais|pol[íi]ticos)|controle de constitucionalidade", "Direito Constitucional"),
    # Contratações: licitações, contratos administrativos, fiscalização (Lei 14.133/IN SGD/IN 5)
    (r"14\.133|11\.462|instru[çc][aã]o normativa n\.?.? ?5|IN n\.?.? ?5/2017|"
     r"execu[çc][aã]o d[eo]s? contratos|fiscalizador do contrato|preposto|"
     r"gest[aã]o (e fiscaliza|de contrato)|notifica[çc][aã]o de irregularidades|"
     r"\blicita[çc]|\bpreg[ãa]o\b|dispensa de licita|inexigibilidade|julgamento objetivo|"
     r"crit[ée]rio de julgamento|contrato de efici[êe]ncia", "Contratações de TI"),
    (r"improbidade|8\.429|contencioso administrativo|controle jurisdicional|"
     r"agentes p[úu]blicos|processo administrativo disciplinar|organiza[çc][aã]o administrativa|"
     r"autarquia|sociedade de economia mista|empresa p[úu]blica|ato administrativo|"
     r"presun[çc][aã]o de legitimidade|poder (de pol[íi]cia|hier[áa]rquico|disciplinar)|"
     r"responsabiliza[çc][aã]o do Estado|responsabilidade civil do Estado|"
     r"administra[çc][aã]o (p[úu]blica )?(direta|indireta|descentralizada|desconcentrada)|"
     r"[óo]rg[ãa]o p[úu]blico", "Direito Administrativo"),
    (r"abordagens.*administra|evolu[çc][aã]o da administra[çc][aã]o p[úu]blica|"
     r"nova gest[aã]o p[úu]blica|fun[çc][õo]es administrativas|gest[aã]o de pessoas|"
     r"lideran[çc]a|mapeamento de processos|gest[aã]o de processos|gest[aã]o da qualidade|"
     r"modelos de excel[êe]ncia|estilos motivacionais|administra[çc][aã]o de materiais|"
     r"\bESG\b|estrutura organizacional", "Administração Pública"),
]


def parse_prova(txt, lo, hi):
    """Itens C/E de linha única. Retorna {num: (statement, header)} — o header é
    o último comando 'julgue...' que precede o item (usado p/ classificar básicos)."""
    items, header = {}, None
    for line in txt.splitlines():
        line = line.strip()
        if re.search(r"julgue os|julgue o |julgue (os )?pr[óo]ximos|julgue (os )?seguintes",
                     line, re.IGNORECASE):
            header = line
        m = re.match(r"^(\d{2,3})\s+(.+)", line)
        if m and lo <= int(m.group(1)) <= hi:
            stmt = m.group(2).strip()
            if len(stmt) >= 40:
                items[int(m.group(1))] = (stmt, header)
    return items


def _match(text, table):
    if not text:
        return None
    for pat, bloco in table:
        if re.search(pat, text, re.IGNORECASE):
            return bloco
    return None


def classify(stmt, header=None, by_header=False):
    """by_header (básicos): classifica pelo comando de seção.
    keyword (específicos): tenta o enunciado e, se falhar, cai no header da
    seção (que costuma nomear o tema: 'Acerca de data warehouse... julgue')."""
    if by_header:
        # comando de seção primeiro; em "situação hipotética" (header genérico),
        # cai no conteúdo do enunciado contra as mesmas categorias legais/admin.
        return _match(header, HEADER_CLASSIF) or _match(stmt, HEADER_CLASSIF)
    return _match(stmt, CLASSIF) or _match(header, CLASSIF)


def build(caderno):
    # presets AUFC + genérico (qualquer caderno via args)
    PRESETS = {
        # prova_f, gab_f, lo, hi, by_header, caderno, cargo, concurso, id_prefix, label
        "espec":      ("p1_espec.txt", "p4_gab.txt", 101, 200, False, "001", "AUFC-TI",
                       "TCU25AUFC", "aufc25-", "TCU 2025 AUFC TI (CEBRASPE)"),
        "cb1":        ("p2_basic.txt", "p5_gab.txt", 1, 100, True, "CB1", "AUFC-TI",
                       "TCU25AUFC", "aufc25-", "TCU 2025 AUFC TI (CEBRASPE)"),
        "tefc-espec": ("tc_001.txt", "t2_gab.txt", 51, 90, True, "001", "TEFC",
                       "TCU25TEFC", "tcu25tefc-", "TCU 2025 TEFC (CEBRASPE)"),
    }
    prova_f, gab_f, lo, hi, by_header, cad, cargo, conc, idp, label = PRESETS[caderno]
    gab = parse_gabarito(read(gab_f))
    prova = parse_prova(read(prova_f), lo, hi)

    itens, sem_key, anulados, sem_bloco = [], [], [], []
    for num, (stmt, header) in sorted(prova.items()):
        key = gab.get(num)
        if key == "X":
            anulados.append(num); continue
        if key not in ("C", "E"):
            sem_key.append(num); continue
        bloco = classify(stmt, header, by_header=by_header)
        if not bloco:
            sem_bloco.append(num); continue
        itens.append({
            "id": f"{idp}{num}",
            "bloco": bloco,
            "subtopic": f"questão {num} — {label}",
            "statement": stmt,
            "key": key,
            "justification": f"Item oficial {label}, questão {num}. "
                             f"Gabarito definitivo: {key}.",
            "source": {"banca": "CEBRASPE", "concurso": conc,
                       "ano": 2025, "cargo": cargo,
                       "caderno": cad, "questao": num},
        })
    return itens, {"sem_key": sem_key, "anulados": anulados, "sem_bloco": sem_bloco,
                   "gab_total": len(gab), "prova_total": len(prova)}


def main():
    ap = argparse.ArgumentParser(description="Parser itens reais TCU 2025 AUFC.")
    ap.add_argument("--caderno", choices=["espec", "cb1", "tefc-espec"], default="espec")
    ap.add_argument("--append-to", metavar="ITEMS_JSON")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--sample", type=int, default=0, help="mostra N itens p/ conferência")
    args = ap.parse_args()

    itens, rel = build(args.caderno)
    from collections import Counter
    byb = Counter(i["bloco"] for i in itens)
    dist = Counter(i["key"] for i in itens)
    print(f"  caderno={args.caderno}: prova={rel['prova_total']} gab={rel['gab_total']} "
          f"→ {len(itens)} itens válidos (C={dist['C']}, E={dist['E']})", file=sys.stderr)
    print(f"  por bloco: {dict(byb)}", file=sys.stderr)
    print(f"  anulados(X)={rel['anulados']}", file=sys.stderr)
    print(f"  sem_bloco(classif)={rel['sem_bloco']}", file=sys.stderr)
    if rel["sem_key"]:
        print(f"  ⚠ sem_key (prova sem gabarito)={rel['sem_key']}", file=sys.stderr)

    for it in itens[:args.sample]:
        print(f"\n  [{it['id']}] {it['bloco']} | {it['key']}\n    {it['statement'][:160]}",
              file=sys.stderr)

    # valida por bloco
    byblo = {}
    for it in itens:
        byblo.setdefault(it["bloco"], []).append(it)
    for bloco, group in byblo.items():
        seed_common.validate(group, bloco)

    if args.dry_run or not args.append_to:
        print("\n  --dry-run: validado, nada salvo.", file=sys.stderr)
        return

    with open(args.append_to, encoding="utf-8") as f:
        existing = json.load(f)
    ids = {i["id"] for i in existing}
    novos = [i for i in itens if i["id"] not in ids]
    merged = existing + novos
    with open(args.append_to, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    print(f"  +{len(novos)} itens reais ({len(existing)}→{len(merged)}). Salvo.", file=sys.stderr)


if __name__ == "__main__":
    main()
