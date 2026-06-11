#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
direito_adm_seed.py — banco curado de itens C/E do bloco
"Direito Administrativo" (era 0 itens). 15 itens (diradm-i1..i15)
cobrindo os 12 átomos.

Fonte estável: CF/88 (arts. 37, 41), Lei 8.112/90, Lei 9.784/99,
Lei 14.133/2021, Lei 8.987/95, Súmula 473 STF e doutrina clássica
(ato administrativo, poderes, responsabilidade civil, organização
administrativa, regime jurídico-administrativo). `source` por item (ADR-0003).

CONTRATO: { id, bloco, subtopic, statement, key in {C,E}, justification, source }
INVARIANTE: validate() trava o gate (ver app/js/data.js:36). SystemExit(1) se falhar.
USO: python direito_adm_seed.py --dry-run | --append-to items.json  (rode de app/data/)
"""

import argparse
import json
import sys
from collections import Counter

BLOCO = "Direito Administrativo"

ITEMS = [
    {
        "id": "diradm-i1", "subtopic": "requisitos do ato administrativo", "key": "C",
        "statement": "São requisitos do ato administrativo a competência, a finalidade, "
                     "a forma, o motivo e o objeto; os três primeiros são, em regra, "
                     "vinculados, ao passo que motivo e objeto podem comportar "
                     "discricionariedade (mérito).",
        "justification": "Correto. Competência, finalidade e forma tendem a ser "
                         "vinculados; motivo e objeto compõem o mérito (juízo de "
                         "conveniência e oportunidade).",
        "source": "Doutrina — elementos do ato administrativo (CO-FI-FO-MO-OB)",
    },
    {
        "id": "diradm-i2", "subtopic": "teoria dos motivos determinantes", "key": "E",
        "statement": "Pela teoria dos motivos determinantes, ainda que os motivos "
                     "declarados sejam falsos ou inexistentes, o ato permanece válido "
                     "quando a lei não exigia motivação.",
        "justification": "Falso. Uma vez motivado, o ato vincula-se aos motivos "
                         "expostos; se forem falsos ou inexistentes, o ato é inválido, "
                         "ainda que a motivação não fosse obrigatória.",
        "source": "Teoria dos motivos determinantes",
    },
    {
        "id": "diradm-i3", "subtopic": "poder de polícia", "key": "C",
        "statement": "O poder de polícia é a atividade pela qual a Administração limita "
                     "o exercício de direitos individuais em benefício do interesse "
                     "público, podendo manifestar-se por atos normativos e concretos, "
                     "preventivos ou repressivos.",
        "justification": "Correto. O poder de polícia condiciona/limita direitos em prol "
                         "do interesse público e abrange atuação normativa e concreta.",
        "source": "Doutrina — poder de polícia",
    },
    {
        "id": "diradm-i4", "subtopic": "poder hierárquico", "key": "E",
        "statement": "O poder hierárquico autoriza a Administração a aplicar sanções a "
                     "particulares que descumpram normas administrativas, "
                     "independentemente de vínculo especial.",
        "justification": "Falso. O poder hierárquico é interno (ordenar, fiscalizar, "
                         "rever, delegar/avocar) na estrutura administrativa; sancionar "
                         "particulares sem vínculo especial é exercício do poder de "
                         "polícia.",
        "source": "Doutrina — poderes hierárquico, disciplinar e de polícia",
    },
    {
        "id": "diradm-i5", "subtopic": "responsabilidade civil — risco administrativo", "key": "C",
        "statement": "A responsabilidade civil do Estado por danos que seus agentes "
                     "causarem a terceiros é, em regra, objetiva, na modalidade do risco "
                     "administrativo, admitindo excludentes como culpa exclusiva da "
                     "vítima e força maior.",
        "justification": "Correto. O art. 37, §6º, da CF/88 adota a responsabilidade "
                         "objetiva sob a teoria do risco administrativo (que admite "
                         "excludentes/atenuantes).",
        "source": "CF/88, art. 37, §6º — risco administrativo",
    },
    {
        "id": "diradm-i6", "subtopic": "responsabilidade civil — risco integral", "key": "E",
        "statement": "O Brasil adota, como regra geral, a teoria do risco integral, de "
                     "modo que o Estado responde por todo dano sem qualquer possibilidade "
                     "de excludente de responsabilidade.",
        "justification": "Falso. A regra é o risco administrativo (com excludentes); o "
                         "risco integral é excepcional (p. ex. dano nuclear e dano "
                         "ambiental).",
        "source": "Risco administrativo (regra) x risco integral (exceção)",
    },
    {
        "id": "diradm-i7", "subtopic": "estabilidade (Lei 8.112/90)", "key": "C",
        "statement": "O servidor nomeado para cargo de provimento efetivo em virtude de "
                     "concurso público adquire estabilidade após três anos de efetivo "
                     "exercício, condicionada à aprovação em avaliação especial de "
                     "desempenho.",
        "justification": "Correto. Art. 41 da CF/88 c/c Lei 8.112/90: estabilidade em 3 "
                         "anos, dependente de avaliação especial de desempenho.",
        "source": "CF/88, art. 41; Lei 8.112/90",
    },
    {
        "id": "diradm-i8", "subtopic": "cargo em comissão", "key": "E",
        "statement": "A nomeação para cargo em comissão, declarado em lei de livre "
                     "nomeação e exoneração, depende de prévia aprovação em concurso "
                     "público.",
        "justification": "Falso. O cargo em comissão é de livre nomeação e exoneração, "
                         "destinado a atribuições de direção, chefia e assessoramento, e "
                         "dispensa concurso público.",
        "source": "CF/88, art. 37, II e V",
    },
    {
        "id": "diradm-i9", "subtopic": "desconcentração x descentralização", "key": "C",
        "statement": "Na desconcentração há distribuição interna de competências dentro "
                     "de uma mesma pessoa jurídica, com hierarquia; na descentralização, "
                     "a competência é transferida a outra pessoa jurídica, sem "
                     "subordinação hierárquica, mas sujeita a controle finalístico.",
        "justification": "Correto. Desconcentração é interna (com hierarquia); "
                         "descentralização envolve outra pessoa, com vinculação "
                         "(controle finalístico), não hierarquia.",
        "source": "Doutrina — desconcentração x descentralização",
    },
    {
        "id": "diradm-i10", "subtopic": "autarquias", "key": "E",
        "statement": "As autarquias são pessoas jurídicas de direito privado, criadas "
                     "mediante autorização legal para a prestação de serviços públicos e "
                     "integrantes da Administração direta.",
        "justification": "Falso. A autarquia é pessoa jurídica de direito PÚBLICO, "
                         "CRIADA diretamente por lei (não apenas autorizada) e integra a "
                         "Administração INDIRETA.",
        "source": "DL 200/67; CF/88, art. 37, XIX",
    },
    {
        "id": "diradm-i11", "subtopic": "autotutela e decadência (Lei 9.784/99)", "key": "C",
        "statement": "A Administração tem o dever de anular seus atos ilegais e a "
                     "faculdade de revogar os inoportunos; o direito de anular atos de "
                     "que decorram efeitos favoráveis aos destinatários decai em cinco "
                     "anos, salvo comprovada má-fé.",
        "justification": "Correto. Lei 9.784/99, arts. 53 (anular/revogar) e 54 "
                         "(decadência quinquenal, ressalvada a má-fé).",
        "source": "Lei 9.784/99, arts. 53 e 54",
    },
    {
        "id": "diradm-i12", "subtopic": "modalidades de licitação (Lei 14.133/2021)", "key": "C",
        "statement": "A Lei 14.133/2021 prevê as modalidades pregão, concorrência, "
                     "concurso, leilão e diálogo competitivo, tendo extinguido as "
                     "modalidades tomada de preços e convite.",
        "justification": "Correto. A nova lei manteve/criou cinco modalidades e extinguiu "
                         "tomada de preços e convite.",
        "source": "Lei 14.133/2021, art. 28",
    },
    {
        "id": "diradm-i13", "subtopic": "pregão (Lei 14.133/2021)", "key": "E",
        "statement": "Na Lei 14.133/2021, o pregão é a modalidade obrigatória para a "
                     "contratação de serviços técnicos especializados de natureza "
                     "predominantemente intelectual, como projetos de engenharia.",
        "justification": "Falso. O pregão destina-se a bens e serviços COMUNS e é VEDADO "
                         "para serviços técnicos de natureza predominantemente "
                         "intelectual.",
        "source": "Lei 14.133/2021, art. 29 (vedação do pregão)",
    },
    {
        "id": "diradm-i14", "subtopic": "continuidade do serviço público", "key": "E",
        "statement": "Pelo princípio da continuidade do serviço público, é absolutamente "
                     "vedada a interrupção do fornecimento ao usuário, mesmo em caso de "
                     "inadimplemento, após prévio aviso.",
        "justification": "Falso. Admite-se a interrupção, após aviso prévio, por "
                         "inadimplemento do usuário ou por razões de ordem técnica e de "
                         "segurança; a continuidade não é absoluta.",
        "source": "Lei 8.987/95, art. 6º, §3º",
    },
    {
        "id": "diradm-i15", "subtopic": "regime jurídico-administrativo", "key": "C",
        "statement": "O regime jurídico-administrativo assenta-se sobre dois pilares: a "
                     "supremacia do interesse público sobre o particular e a "
                     "indisponibilidade do interesse público pela Administração.",
        "justification": "Correto. É o binômio (supremacia + indisponibilidade) que "
                         "estrutura o regime jurídico-administrativo.",
        "source": "Doutrina — binômio do regime jurídico-administrativo",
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
    ap = argparse.ArgumentParser(description="Banco curado C/E — bloco Direito Administrativo.")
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
