#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
afo_seed.py — banco curado de itens C/E do bloco "AFO / Orçamento Público"
(era 0 itens). 12 itens (afo-i1..i12) cobrindo os 6 átomos.

Peso baixo na prova (gaps E-02: ~1-2 questões) — conjunto enxuto, mas
ancorado em fonte estável: CF/88 (arts. 165-167), Lei 4.320/64, LRF
(LC 101/2000), Lei 10.180/2001. `source` por item (ADR-0003).

Padrão seed_common: só BLOCO + ITEMS + build().
USO: python afo_seed.py --dry-run | --append-to items.json
"""

import seed_common

BLOCO = "AFO / Orçamento Público"

ITEMS = [
    {
        "id": "afo-i1", "subtopic": "princípio da universalidade", "key": "C",
        "statement": "Pelo princípio orçamentário da universalidade, a lei orçamentária "
                     "anual deve conter todas as receitas e despesas de todos os Poderes, "
                     "órgãos e entidades da administração direta e indireta.",
        "justification": "Correto. A universalidade exige que o orçamento abranja a "
                         "totalidade das receitas e despesas.",
        "source": "Lei 4.320/64; CF/88, art. 165 — princípio da universalidade",
    },
    {
        "id": "afo-i2", "subtopic": "princípio da exclusividade", "key": "E",
        "statement": "O princípio da exclusividade veda que a lei orçamentária anual "
                     "contenha qualquer dispositivo estranho à previsão da receita e à "
                     "fixação da despesa, sem qualquer exceção.",
        "justification": "Falso. A própria CF (art. 165, §8º) ressalva a autorização "
                         "para abertura de créditos suplementares e a contratação de "
                         "operações de crédito.",
        "source": "CF/88, art. 165, §8º — exclusividade e ressalvas",
    },
    {
        "id": "afo-i3", "subtopic": "PPA", "key": "C",
        "statement": "O Plano Plurianual estabelece, de forma regionalizada, diretrizes, "
                     "objetivos e metas da administração para as despesas de capital e "
                     "para os programas de duração continuada, com vigência de quatro "
                     "anos.",
        "justification": "Correto. É a definição do PPA (CF/88, art. 165, §1º).",
        "source": "CF/88, art. 165, §1º — PPA",
    },
    {
        "id": "afo-i4", "subtopic": "LDO", "key": "E",
        "statement": "A Lei de Diretrizes Orçamentárias tem vigência de quatro anos e "
                     "estabelece a programação financeira detalhada de cada órgão para o "
                     "exercício seguinte.",
        "justification": "Falso. A LDO é anual; orienta a elaboração da LOA, dispõe sobre "
                         "metas e prioridades, alterações na legislação tributária e "
                         "equilíbrio fiscal — não detalha a programação por órgão.",
        "source": "CF/88, art. 165, §2º — LDO",
    },
    {
        "id": "afo-i5", "subtopic": "LRF — equilíbrio", "key": "C",
        "statement": "A Lei de Responsabilidade Fiscal fixa limites para a despesa com "
                     "pessoal e para o endividamento e exige metas fiscais, sob a lógica "
                     "do planejamento, da transparência e da responsabilização.",
        "justification": "Correto. São pilares da LRF (LC 101/2000): planejamento, "
                         "transparência, controle e responsabilização na gestão fiscal.",
        "source": "LC 101/2000 (LRF)",
    },
    {
        "id": "afo-i6", "subtopic": "LRF — fim de mandato", "key": "E",
        "statement": "Segundo a LRF, é permitido ao gestor, nos dois últimos "
                     "quadrimestres do mandato, contrair obrigação de despesa que não "
                     "possa ser integralmente cumprida dentro dele.",
        "justification": "Falso. O art. 42 da LRF veda contrair, nos dois últimos "
                         "quadrimestres do mandato, obrigação que não possa ser cumprida "
                         "no exercício ou sem disponibilidade de caixa para o exercício "
                         "seguinte.",
        "source": "LC 101/2000, art. 42",
    },
    {
        "id": "afo-i7", "subtopic": "classificação por natureza", "key": "C",
        "statement": "Quanto à natureza, as receitas e as despesas públicas "
                     "classificam-se em correntes e de capital.",
        "justification": "Correto. É a categoria econômica básica (correntes e de "
                         "capital) da Lei 4.320/64.",
        "source": "Lei 4.320/64 — categorias econômicas",
    },
    {
        "id": "afo-i8", "subtopic": "receitas de capital", "key": "E",
        "statement": "As receitas de capital incluem a receita tributária e as "
                     "contribuições, por decorrerem do poder de tributar do Estado.",
        "justification": "Falso. A receita tributária é receita CORRENTE; as receitas de "
                         "capital decorrem de operações de crédito, alienação de bens, "
                         "amortização de empréstimos e transferências de capital.",
        "source": "Lei 4.320/64 — receitas correntes x de capital",
    },
    {
        "id": "afo-i9", "subtopic": "estágios da despesa", "key": "C",
        "statement": "Os estágios da despesa pública orçamentária são, na ordem, o "
                     "empenho, a liquidação e o pagamento.",
        "justification": "Correto. São os três estágios da despesa (Lei 4.320/64).",
        "source": "Lei 4.320/64 — estágios da despesa",
    },
    {
        "id": "afo-i10", "subtopic": "empenho x liquidação", "key": "E",
        "statement": "A liquidação da despesa é o ato emanado de autoridade competente "
                     "que cria para o Estado a obrigação de pagamento e reserva a dotação "
                     "orçamentária.",
        "justification": "Falso. Essa é a definição do EMPENHO (art. 58). A liquidação "
                         "(art. 63) é a verificação do direito do credor com base nos "
                         "títulos e documentos comprobatórios.",
        "source": "Lei 4.320/64, arts. 58 e 63",
    },
    {
        "id": "afo-i11", "subtopic": "Lei 10.180/2001", "key": "C",
        "statement": "A Lei 10.180/2001 organiza e disciplina os Sistemas de Planejamento "
                     "e de Orçamento Federal, de Administração Financeira, de "
                     "Contabilidade e de Controle Interno do Poder Executivo federal.",
        "justification": "Correto. É o objeto da Lei 10.180/2001.",
        "source": "Lei 10.180/2001",
    },
    {
        "id": "afo-i12", "subtopic": "princípio da anualidade", "key": "E",
        "statement": "Pelo princípio da anualidade orçamentária, o orçamento é elaborado "
                     "para um período de quatro anos, coincidente com o mandato do chefe "
                     "do Poder Executivo.",
        "justification": "Falso. A anualidade refere-se ao período de um ano (exercício "
                         "financeiro); o horizonte de quatro anos é o do PPA.",
        "source": "Princípio da anualidade (exercício financeiro = 1 ano)",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def main():
    seed_common.run_cli(
        BLOCO, build(),
        "Banco curado C/E - bloco AFO / Orçamento Público.",
    )


if __name__ == "__main__":
    main()
