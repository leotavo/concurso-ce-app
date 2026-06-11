#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
direito_const_seed.py — banco curado de itens C/E do bloco
"Direito Constitucional" (era 0 itens). 15 itens (dirconst-i1..i15)
cobrindo os 14 átomos.

Fonte estável: CF/88 (arts. 1º, 4º, 5º, 37, 60, 127, 150, 1xx), teoria do
poder constituinte, controle de constitucionalidade (difuso x concentrado),
EC 103/2019. `source` por item (ADR-0003). Itens curados — não gerados por API.

CONTRATO: { id, bloco, subtopic, statement, key in {C,E}, justification, source }
INVARIANTE: validate() trava o gate (ver app/js/data.js:36). SystemExit(1) se falhar.
USO: python direito_const_seed.py --dry-run | --append-to items.json  (rode de app/data/)
"""

import argparse
import json
import sys
from collections import Counter

BLOCO = "Direito Constitucional"

ITEMS = [
    {
        "id": "dirconst-i1", "subtopic": "classificação da Constituição", "key": "C",
        "statement": "Quanto à estabilidade, a Constituição de 1988 é rígida, pois exige "
                     "processo legislativo mais solene e dificultoso para sua alteração "
                     "do que o exigido para as leis comuns.",
        "justification": "Correto. A CF/88 é rígida (não imutável): admite emenda, mas "
                         "por rito mais árduo (art. 60).",
        "source": "CF/88, art. 60 — rigidez constitucional",
    },
    {
        "id": "dirconst-i2", "subtopic": "poder constituinte", "key": "E",
        "statement": "O poder constituinte derivado reformador é inicial, ilimitado e "
                     "incondicionado, não se sujeitando a limitações impostas pela "
                     "Constituição.",
        "justification": "Falso. Essas são características do poder constituinte "
                         "ORIGINÁRIO. O derivado reformador é instituído, limitado e "
                         "condicionado (limites materiais, circunstanciais e formais).",
        "source": "Teoria do poder constituinte (originário x derivado)",
    },
    {
        "id": "dirconst-i3", "subtopic": "fundamentos da República (art. 1º)", "key": "C",
        "statement": "São fundamentos da República Federativa do Brasil, entre outros, a "
                     "soberania, a cidadania, a dignidade da pessoa humana, os valores "
                     "sociais do trabalho e da livre iniciativa e o pluralismo político.",
        "justification": "Correto. Rol do art. 1º da CF/88 (mnemônico SO-CI-DI-VA-PLU).",
        "source": "CF/88, art. 1º",
    },
    {
        "id": "dirconst-i4", "subtopic": "princípios das relações internacionais", "key": "E",
        "statement": "A prevalência dos direitos humanos e a defesa da paz são "
                     "fundamentos da República inscritos no art. 1º, que regem a "
                     "organização interna do Estado brasileiro.",
        "justification": "Falso. São PRINCÍPIOS que regem o Brasil nas RELAÇÕES "
                         "INTERNACIONAIS (art. 4º), não fundamentos do art. 1º.",
        "source": "CF/88, art. 4º (relações internacionais)",
    },
    {
        "id": "dirconst-i5", "subtopic": "remédios constitucionais — HC e HD", "key": "C",
        "statement": "O habeas corpus tutela a liberdade de locomoção ameaçada por "
                     "ilegalidade ou abuso de poder; o habeas data assegura o "
                     "conhecimento ou a retificação de informações pessoais constantes "
                     "de registros de entidades governamentais ou de caráter público.",
        "justification": "Correto. HC protege o ir e vir (art. 5º, LXVIII); HD trata de "
                         "informações pessoais do impetrante (art. 5º, LXXII).",
        "source": "CF/88, art. 5º, LXVIII e LXXII",
    },
    {
        "id": "dirconst-i6", "subtopic": "mandado de segurança (residual)", "key": "E",
        "statement": "O mandado de segurança é o remédio cabível para proteger direito "
                     "líquido e certo amparado por habeas corpus ou habeas data.",
        "justification": "Falso. O MS tem caráter residual: cabe para proteger direito "
                         "líquido e certo NÃO amparado por habeas corpus ou habeas data "
                         "(art. 5º, LXIX).",
        "source": "CF/88, art. 5º, LXIX",
    },
    {
        "id": "dirconst-i7", "subtopic": "mandado de injunção", "key": "C",
        "statement": "O mandado de injunção é cabível sempre que a falta de norma "
                     "regulamentadora torne inviável o exercício dos direitos e "
                     "liberdades constitucionais e das prerrogativas inerentes à "
                     "nacionalidade, à soberania e à cidadania.",
        "justification": "Correto. É a hipótese do art. 5º, LXXI, da CF/88 (síndrome de "
                         "inefetividade por omissão regulamentadora).",
        "source": "CF/88, art. 5º, LXXI",
    },
    {
        "id": "dirconst-i8", "subtopic": "cláusulas pétreas", "key": "E",
        "statement": "A forma federativa de Estado pode ser objeto de deliberação de "
                     "proposta de emenda tendente a aboli-la, desde que aprovada por três "
                     "quintos dos membros das Casas do Congresso.",
        "justification": "Falso. A forma federativa é cláusula pétrea: não será sequer "
                         "objeto de deliberação a PEC tendente a aboli-la (art. 60, §4º, I).",
        "source": "CF/88, art. 60, §4º, I",
    },
    {
        "id": "dirconst-i9", "subtopic": "princípios da Administração (art. 37)", "key": "C",
        "statement": "A administração pública direta e indireta de qualquer dos Poderes "
                     "da União, dos Estados, do DF e dos Municípios obedecerá aos "
                     "princípios de legalidade, impessoalidade, moralidade, publicidade "
                     "e eficiência.",
        "justification": "Correto. É o caput do art. 37 da CF/88 (princípios LIMPE).",
        "source": "CF/88, art. 37, caput",
    },
    {
        "id": "dirconst-i10", "subtopic": "separação de poderes", "key": "E",
        "statement": "Vigora no Brasil a separação absoluta de Poderes, sendo vedado a "
                     "qualquer Poder o exercício de funções típicas de outro.",
        "justification": "Falso. A separação é flexível, com freios e contrapesos: cada "
                         "Poder exerce funções típicas e também funções atípicas dos "
                         "demais (ex.: o Legislativo julga e administra).",
        "source": "CF/88, art. 2º — separação flexível (freios e contrapesos)",
    },
    {
        "id": "dirconst-i11", "subtopic": "controle difuso", "key": "C",
        "statement": "No controle difuso, qualquer juiz ou tribunal pode reconhecer, no "
                     "caso concreto e de forma incidental, a inconstitucionalidade de "
                     "norma, produzindo efeitos, em regra, entre as partes (inter partes).",
        "justification": "Correto. O controle difuso é incidental e, em regra, de efeitos "
                         "inter partes.",
        "source": "Controle difuso de constitucionalidade",
    },
    {
        "id": "dirconst-i12", "subtopic": "controle concentrado (ADI)", "key": "E",
        "statement": "Na ação direta de inconstitucionalidade, a declaração de "
                     "inconstitucionalidade pelo STF produz, em regra, efeitos apenas "
                     "entre as partes e a partir do trânsito em julgado (ex nunc).",
        "justification": "Falso. Em regra, a decisão em ADI tem eficácia contra todos "
                         "(erga omnes) e efeitos retroativos (ex tunc), admitida a "
                         "modulação temporal pelo STF.",
        "source": "Lei 9.868/99; controle concentrado (erga omnes / ex tunc)",
    },
    {
        "id": "dirconst-i13", "subtopic": "Ministério Público", "key": "C",
        "statement": "O Ministério Público é instituição permanente, essencial à função "
                     "jurisdicional do Estado, incumbindo-lhe a defesa da ordem jurídica, "
                     "do regime democrático e dos interesses sociais e individuais "
                     "indisponíveis.",
        "justification": "Correto. É a definição do art. 127, caput, da CF/88.",
        "source": "CF/88, art. 127, caput",
    },
    {
        "id": "dirconst-i14", "subtopic": "anterioridade tributária", "key": "E",
        "statement": "Pelo princípio da anterioridade, todo tributo só pode ser cobrado "
                     "no exercício financeiro seguinte ao da publicação da lei que o "
                     "instituiu ou aumentou, sem qualquer exceção.",
        "justification": "Falso. Há exceções constitucionais (p. ex. II, IE, IPI, IOF e "
                         "empréstimo compulsório por guerra/calamidade), exigíveis de "
                         "imediato.",
        "source": "CF/88, art. 150, III, 'b', e §1º (exceções)",
    },
    {
        "id": "dirconst-i15", "subtopic": "EC 103/2019", "key": "C",
        "statement": "A Emenda Constitucional nº 103/2019 promoveu a reforma da "
                     "Previdência, estabelecendo, entre outras mudanças, idade mínima "
                     "para aposentadoria no Regime Geral e nos regimes próprios de "
                     "previdência social.",
        "justification": "Correto. A EC 103/2019 instituiu, em regra, idade mínima e "
                         "novas regras de cálculo e transição.",
        "source": "EC 103/2019 — Reforma da Previdência",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def validate(items):
    """Invariante executável — espelha app/js/data.js:36 e trava o gate."""
    erros, vistos = [], set()
    for i, it in enumerate(items):
        rot = it.get("id") or f"#{i}"
        for campo in ("id", "bloco", "subtopic", "statement", "key", "justification"):
            if not it.get(campo):
                erros.append(f"{rot}: campo obrigatório ausente/vazio: {campo}")
        if it.get("key") not in ("C", "E"):
            erros.append(f"{rot}: key inválida ({it.get('key')!r}); deve ser 'C' ou 'E'")
        if it.get("bloco") != BLOCO:
            erros.append(f"{rot}: bloco {it.get('bloco')!r} != {BLOCO!r}")
        if not it.get("source"):
            erros.append(f"{rot}: sem `source` (quarentena de evidência exige fundamento)")
        if it.get("id") in vistos:
            erros.append(f"{rot}: id duplicado")
        vistos.add(it.get("id"))
    if erros:
        print("INVARIANTE VIOLADA — gate travado:", file=sys.stderr)
        for e in erros:
            print(f"  ✗ {e}", file=sys.stderr)
        raise SystemExit(1)
    return items


def main():
    ap = argparse.ArgumentParser(description="Banco curado C/E — bloco Direito Constitucional.")
    ap.add_argument("--out", default="-", help="arquivo de saída (padrão: stdout)")
    ap.add_argument("--append-to", metavar="ITEMS_JSON",
                    help="anexa a um items.json existente (idempotente por id)")
    ap.add_argument("--dry-run", action="store_true", help="valida e resume; nada é salvo")
    args = ap.parse_args()

    items = validate(build())
    dist = Counter(it["key"] for it in items)
    print(f"  {len(items)} itens válidos — bloco {BLOCO!r} "
          f"(C={dist['C']}, E={dist['E']})", file=sys.stderr)

    if args.dry_run:
        print("  --dry-run: invariante OK, nada salvo.", file=sys.stderr)
        return

    if args.append_to:
        try:
            with open(args.append_to, encoding="utf-8") as f:
                existing = json.load(f)
            existing_ids = {it["id"] for it in existing}
            novos = [it for it in items if it["id"] not in existing_ids]
            merged = existing + novos
            print(f"  +{len(novos)} novos itens ({len(existing)} existentes "
                  f"→ {len(merged)} total)", file=sys.stderr)
            out_data = merged
        except FileNotFoundError:
            out_data = items
    else:
        out_data = items

    out_json = json.dumps(out_data, ensure_ascii=False, indent=2)
    out_path = args.append_to if (args.append_to and args.out == "-") else args.out
    if out_path == "-":
        print(out_json)
    else:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(out_json)
        print(f"  Salvo em {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
