#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
controle_externo_seed.py — banco curado de itens C/E do bloco
"Controle Externo" (Básicos), gap P0 do plano MVP (docs/plano-mvp-aufc-ti.md).

POR QUE ESTE SCRIPT EXISTE
--------------------------
O bloco "Controle Externo" já existe em data/atoms.json (átomos ctrl-ext-1..9),
mas tinha ZERO itens C/E para treinar — logo, não era exercitável no app.
Estes 15 itens preenchem o gap, ancorados em fonte primária estável
(CF/88 art. 70-75, Lei 8.443/92, Lei 8.429/92, Súmulas STF). Não são gerados
por API: são curados e marcados com `source` para auditoria (M-00 grounding).

CONTRATO (idêntico ao validador do app — app/js/data.js:36)
-----------------------------------------------------------
Cada item: { id, bloco, subtopic, statement, key in {"C","E"}, justification }
O campo extra `source` é ignorado pelo app, mas serve à quarentena de
evidência (ADR-0003): cada asserção aponta seu fundamento legal.

INVARIANTE EXECUTÁVEL (trava o gate)
------------------------------------
validate() replica o invariante do app e ainda exige: id único, key in {C,E},
bloco == "Controle Externo", source não-vazio. Falha = SystemExit(1).

USO
---
  python controle_externo_seed.py --dry-run               # valida e resume, nada salva
  python controle_externo_seed.py --out ce_items.json     # escreve só estes itens
  python controle_externo_seed.py --append-to items.json  # anexa (idempotente por id)

(rode de dentro de app/data/ para os caminhos relativos baterem)
"""

import argparse
import json
import sys
from collections import Counter

BLOCO = "Controle Externo"

# Cada item ancorado em fonte primária. key="C" verdadeiro, key="E" falso.
ITEMS = [
    {
        "id": "ce-1", "subtopic": "conceito e formas de controle", "key": "C",
        "statement": "Quanto ao momento de exercício, o controle da Administração "
                     "Pública pode ser prévio (a priori), concomitante ou subsequente "
                     "(a posteriori).",
        "justification": "Classificação clássica do controle quanto ao momento; as três "
                         "modalidades coexistem no ordenamento.",
        "source": "Doutrina de Direito Administrativo (classificação do controle)",
    },
    {
        "id": "ce-2", "subtopic": "controle externo da União", "key": "C",
        "statement": "O controle externo da União é exercido pelo Congresso Nacional, "
                     "com o auxílio do Tribunal de Contas da União.",
        "justification": "Correto. É a literalidade do art. 71, caput, da CF/88.",
        "source": "CF/88, art. 71, caput",
    },
    {
        "id": "ce-3", "subtopic": "controle interno", "key": "E",
        "statement": "O sistema de controle interno é mantido exclusivamente pelo Poder "
                     "Executivo, não havendo dever de controle interno nos Poderes "
                     "Legislativo e Judiciário.",
        "justification": "Falso. O art. 74 da CF/88 impõe a manutenção de sistema de "
                         "controle interno de forma integrada aos três Poderes.",
        "source": "CF/88, art. 74, caput",
    },
    {
        "id": "ce-4", "subtopic": "natureza do TCU", "key": "E",
        "statement": "O Tribunal de Contas da União integra a estrutura do Poder "
                     "Legislativo, ao qual é hierarquicamente subordinado.",
        "justification": "Falso. O TCU é órgão constitucional autônomo; auxilia o "
                         "Congresso Nacional no controle externo, mas não lhe é "
                         "hierarquicamente subordinado.",
        "source": "CF/88, art. 71; jurisprudência STF (ADI 4190)",
    },
    {
        "id": "ce-5", "subtopic": "contas do Presidente da República", "key": "E",
        "statement": "Compete ao Tribunal de Contas da União julgar, anualmente, as "
                     "contas prestadas pelo Presidente da República.",
        "justification": "Falso. O TCU APRECIA as contas do Presidente mediante parecer "
                         "prévio (art. 71, I); o JULGAMENTO cabe ao Congresso Nacional "
                         "(art. 49, IX).",
        "source": "CF/88, art. 71, I, e art. 49, IX",
    },
    {
        "id": "ce-6", "subtopic": "contas dos administradores", "key": "C",
        "statement": "Compete ao TCU julgar as contas dos administradores e demais "
                     "responsáveis por dinheiros, bens e valores públicos da "
                     "administração direta e indireta.",
        "justification": "Correto. É a competência de julgamento de contas do art. 71, II, "
                         "da CF/88 (distinta da mera apreciação das contas do Presidente).",
        "source": "CF/88, art. 71, II",
    },
    {
        "id": "ce-7", "subtopic": "sustação de atos e contratos", "key": "E",
        "statement": "Constatada ilegalidade, o TCU pode sustar diretamente a execução "
                     "do contrato administrativo impugnado.",
        "justification": "Falso. A sustação do CONTRATO é ato do Congresso Nacional "
                         "(art. 71, §1º). O TCU susta diretamente o ATO; quanto ao "
                         "contrato, só age se Congresso e Executivo se omitirem em 90 "
                         "dias (art. 71, §2º).",
        "source": "CF/88, art. 71, §§1º e 2º",
    },
    {
        "id": "ce-8", "subtopic": "contraditório no TCU (SV 3)", "key": "C",
        "statement": "Nos processos do TCU asseguram-se o contraditório e a ampla defesa "
                     "quando da decisão puder resultar anulação ou revogação de ato "
                     "administrativo que beneficie o interessado, excetuada a apreciação "
                     "da legalidade do ato de concessão inicial de aposentadoria, reforma "
                     "ou pensão.",
        "justification": "Correto. É o enunciado da Súmula Vinculante 3 do STF.",
        "source": "STF, Súmula Vinculante 3",
    },
    {
        "id": "ce-9", "subtopic": "controle parlamentar", "key": "C",
        "statement": "É da competência exclusiva do Congresso Nacional sustar os atos "
                     "normativos do Poder Executivo que exorbitem do poder regulamentar "
                     "ou dos limites de delegação legislativa.",
        "justification": "Correto. Hipótese de controle político-parlamentar do art. 49, V, "
                         "da CF/88.",
        "source": "CF/88, art. 49, V",
    },
    {
        "id": "ce-10", "subtopic": "controle administrativo (autotutela)", "key": "C",
        "statement": "Pela autotutela, a Administração pode anular seus próprios atos "
                     "quando eivados de vícios que os tornem ilegais e revogar os "
                     "inconvenientes ou inoportunos, respeitados os direitos adquiridos.",
        "justification": "Correto. Consolida o enunciado da Súmula 473 do STF.",
        "source": "STF, Súmula 473",
    },
    {
        "id": "ce-11", "subtopic": "controle jurisdicional", "key": "E",
        "statement": "No sistema de jurisdição una, o Poder Judiciário pode revisar o "
                     "mérito do ato administrativo discricionário, substituindo o juízo "
                     "de conveniência e oportunidade do administrador pelo seu próprio.",
        "justification": "Falso. O controle jurisdicional alcança a legalidade e a "
                         "legitimidade do ato; não substitui o mérito (conveniência e "
                         "oportunidade) da decisão discricionária.",
        "source": "CF/88, art. 5º, XXXV; doutrina sobre mérito administrativo",
    },
    {
        "id": "ce-12", "subtopic": "improbidade — espécies (Lei 8.429/92)", "key": "C",
        "statement": "A Lei de Improbidade Administrativa tipifica atos que importam "
                     "enriquecimento ilícito, que causam prejuízo ao erário e que atentam "
                     "contra os princípios da Administração Pública.",
        "justification": "Correto. São as três espécies dos arts. 9º, 10 e 11 da "
                         "Lei 8.429/92.",
        "source": "Lei 8.429/92, arts. 9º, 10 e 11",
    },
    {
        "id": "ce-13", "subtopic": "improbidade — elemento subjetivo", "key": "C",
        "statement": "Após a Lei nº 14.230/2021, a configuração de ato de improbidade "
                     "administrativa exige dolo, não bastando a conduta meramente culposa.",
        "justification": "Correto. A reforma de 2021 passou a exigir dolo, afastando a "
                         "modalidade culposa de dano ao erário antes admitida.",
        "source": "Lei 8.429/92, art. 1º, §§1º a 3º (red. Lei 14.230/21)",
    },
    {
        "id": "ce-14", "subtopic": "abrangência da fiscalização", "key": "C",
        "statement": "A fiscalização exercida pelo controle externo abrange os aspectos "
                     "contábil, financeiro, orçamentário, operacional e patrimonial, "
                     "quanto à legalidade, legitimidade e economicidade.",
        "justification": "Correto. É o alcance da fiscalização previsto no art. 70, "
                         "caput, da CF/88.",
        "source": "CF/88, art. 70, caput",
    },
    {
        "id": "ce-15", "subtopic": "simetria TCU / TCEs / TCDF", "key": "E",
        "statement": "As normas constitucionais relativas ao TCU não se aplicam aos "
                     "Tribunais de Contas dos Estados, que se organizam segundo "
                     "regramento integralmente próprio de cada ente federativo.",
        "justification": "Falso. O art. 75 da CF/88 determina que as normas sobre o TCU "
                         "se aplicam, no que couber, à organização, composição e "
                         "fiscalização dos Tribunais de Contas dos Estados e do DF.",
        "source": "CF/88, art. 75",
    },
]


def build():
    """Materializa os itens com o campo `bloco` fixo."""
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def validate(items):
    """Invariante executável. Espelha app/js/data.js:36 e trava o gate.

    Falha (SystemExit) se: campo obrigatório ausente, key fora de {C,E},
    bloco divergente, id duplicado ou source vazio.
    """
    erros = []
    vistos = set()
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
    ap = argparse.ArgumentParser(description="Banco curado C/E — bloco Controle Externo.")
    ap.add_argument("--out", default="-",
                    help="arquivo de saída (padrão: stdout)")
    ap.add_argument("--append-to", metavar="ITEMS_JSON",
                    help="anexa estes itens a um items.json existente (idempotente por id)")
    ap.add_argument("--dry-run", action="store_true",
                    help="valida e resume; nada é salvo")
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
