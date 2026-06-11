#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
auditoria_gov_seed.py — banco curado de itens C/E do bloco
"Auditoria Governamental" (Básicos), sibling de Controle Externo no
cluster AUFC. Bloco tinha 0 itens; estes 15 (audit-i1..i15) o tornam
exercitável.

Fonte estável: INTOSAI/ISSAI 100-400 (+ Declarações de Lima e do México),
NBASP (IRB), IN TCU 84/2020 e RITCU (instrumentos de fiscalização),
doutrina de auditoria (materialidade, risco, amostragem, evidência,
matriz de achados, tipos de opinião). Cada item carrega `source`
(quarentena de evidência, ADR-0003). Itens curados — não gerados por API.

CONTRATO (idêntico ao validador do app — app/js/data.js:36)
-----------------------------------------------------------
{ id, bloco, subtopic, statement, key in {"C","E"}, justification, source }

INVARIANTE EXECUTÁVEL (trava o gate)
------------------------------------
validate() exige campos obrigatórios, key in {C,E}, bloco correto,
id único (interno) e source não-vazio. Falha = SystemExit(1).

USO
---
  python auditoria_gov_seed.py --dry-run
  python auditoria_gov_seed.py --append-to items.json   # idempotente por id

(rode de dentro de app/data/)
"""

import seed_common

BLOCO = "Auditoria Governamental"

ITEMS = [
    # --- Conceito / finalidade ---
    {
        "id": "audit-i1", "subtopic": "conceito de auditoria", "key": "C",
        "statement": "A auditoria governamental é um processo sistemático, documentado "
                     "e independente de obtenção e avaliação objetiva de evidências para "
                     "verificar a conformidade de atos e fatos com critérios "
                     "preestabelecidos.",
        "justification": "Correto. Sintetiza a definição de auditoria adotada pelas "
                         "normas (caráter sistemático, documentado, independente e "
                         "baseado em evidências).",
        "source": "ISSAI 100 / NBASP — conceito de auditoria do setor público",
    },
    # --- Tipos de auditoria ---
    {
        "id": "audit-i2", "subtopic": "tipos de auditoria", "key": "C",
        "statement": "Quanto à natureza, as auditorias do setor público classificam-se "
                     "em auditoria financeira (de demonstrações contábeis), auditoria de "
                     "conformidade (regularidade) e auditoria operacional (desempenho).",
        "justification": "Correto. São os três tipos definidos pela INTOSAI/ISSAI "
                         "(financial, compliance e performance audit).",
        "source": "ISSAI 100 — tipos de auditoria (financeira/conformidade/operacional)",
    },
    {
        "id": "audit-i3", "subtopic": "auditoria operacional", "key": "E",
        "statement": "A auditoria operacional tem por finalidade exclusiva atestar a "
                     "regularidade e a legalidade dos atos de gestão, não examinando "
                     "economicidade, eficiência ou eficácia.",
        "justification": "Falso. A auditoria operacional examina justamente os 3 E "
                         "(economicidade, eficiência e eficácia); o exame de legalidade/"
                         "regularidade caracteriza a auditoria de conformidade.",
        "source": "ISSAI 300 — auditoria operacional (3 E)",
    },
    # --- Instrumentos de fiscalização (TCU) ---
    {
        "id": "audit-i4", "subtopic": "instrumentos de fiscalização", "key": "C",
        "statement": "São instrumentos de fiscalização do TCU, além da auditoria, o "
                     "levantamento, a inspeção, o acompanhamento e o monitoramento.",
        "justification": "Correto. Rol dos instrumentos de fiscalização previsto no "
                         "Regimento Interno do TCU e na sua normativa de fiscalização.",
        "source": "RITCU, art. 239; IN TCU 84/2020",
    },
    {
        "id": "audit-i5", "subtopic": "levantamento vs inspeção", "key": "E",
        "statement": "A inspeção é o instrumento de fiscalização utilizado para conhecer "
                     "a organização e o funcionamento de órgão ou entidade ainda não "
                     "suficientemente conhecido pelo Tribunal e para identificar objetos "
                     "de fiscalização.",
        "justification": "Falso. Essa é a finalidade do LEVANTAMENTO; a inspeção destina-se "
                         "a suprir omissões e lacunas de informação, esclarecer dúvidas ou "
                         "apurar fatos e denúncias.",
        "source": "RITCU — levantamento (art. 238) e inspeção (art. 240)",
    },
    # --- Normas ---
    {
        "id": "audit-i6", "subtopic": "ISSAI / INTOSAI", "key": "C",
        "statement": "As ISSAI, normas internacionais das entidades fiscalizadoras "
                     "superiores emitidas pela INTOSAI, têm entre seus fundamentos a "
                     "Declaração de Lima e a Declaração do México sobre independência.",
        "justification": "Correto. A Declaração de Lima (INTOSAI-P 1) e a Declaração do "
                         "México (INTOSAI-P 10, independência) são marcos das ISSAI.",
        "source": "INTOSAI-P 1 (Lima) e INTOSAI-P 10 (México)",
    },
    {
        "id": "audit-i7", "subtopic": "NBASP", "key": "E",
        "statement": "As NBASP são normas de auditoria do setor privado, emitidas pelo "
                     "Conselho Federal de Contabilidade, sem aplicação às entidades "
                     "fiscalizadoras superiores.",
        "justification": "Falso. As NBASP são as Normas Brasileiras de Auditoria do Setor "
                         "PÚBLICO, editadas pelo Instituto Rui Barbosa (IRB) com base nas "
                         "ISSAI, voltadas justamente às EFS/tribunais de contas.",
        "source": "NBASP (Instituto Rui Barbosa, baseadas nas ISSAI)",
    },
    # --- Planejamento (materialidade / risco / amostragem) ---
    {
        "id": "audit-i8", "subtopic": "materialidade", "key": "C",
        "statement": "A materialidade refere-se à magnitude de uma omissão ou distorção "
                     "que, isolada ou em conjunto, seja capaz de influenciar as decisões "
                     "dos usuários tomadas com base no relatório.",
        "justification": "Correto. É o conceito de materialidade (relevância) adotado "
                         "nas normas de auditoria.",
        "source": "ISSAI 100/200 — materialidade",
    },
    {
        "id": "audit-i9", "subtopic": "risco de auditoria", "key": "E",
        "statement": "O risco de auditoria é composto unicamente pelo risco de controle, "
                     "não sofrendo influência do risco inerente nem do risco de detecção.",
        "justification": "Falso. O risco de auditoria resulta da combinação do risco "
                         "inerente, do risco de controle e do risco de detecção "
                         "(RA = RI x RC x RD).",
        "source": "Modelo de risco de auditoria (RI x RC x RD)",
    },
    {
        "id": "audit-i10", "subtopic": "amostragem estatística", "key": "C",
        "statement": "Na amostragem estatística, cada item da população tem probabilidade "
                     "conhecida e diferente de zero de ser selecionado, o que permite "
                     "extrapolar os resultados à população e mensurar o risco de "
                     "amostragem.",
        "justification": "Correto. Seleção probabilística é o que distingue a amostragem "
                         "estatística da não estatística e habilita a inferência.",
        "source": "ISSAI 1530 / amostragem em auditoria",
    },
    # --- Execução (papéis de trabalho / técnicas) ---
    {
        "id": "audit-i11", "subtopic": "papéis de trabalho", "key": "C",
        "statement": "Os papéis de trabalho registram o planejamento, a natureza, a "
                     "oportunidade e a extensão dos procedimentos aplicados e as "
                     "conclusões alcançadas, servindo de suporte às opiniões e aos "
                     "achados do auditor.",
        "justification": "Correto. É a função documental dos papéis de trabalho "
                         "(documentação de auditoria).",
        "source": "ISSAI 130 / NBASP — documentação de auditoria",
    },
    {
        "id": "audit-i12", "subtopic": "confiabilidade da evidência", "key": "E",
        "statement": "A confirmação externa (circularização) e a inspeção física "
                     "produzem, em regra, evidência menos confiável do que a obtida "
                     "indiretamente junto às fontes internas da própria entidade "
                     "auditada.",
        "justification": "Falso. Evidência de fonte externa e obtida diretamente pelo "
                         "auditor é, em regra, MAIS confiável do que a de fonte interna "
                         "à entidade.",
        "source": "ISSAI 1500 — confiabilidade da evidência de auditoria",
    },
    # --- Evidências / matriz de achados ---
    {
        "id": "audit-i13", "subtopic": "qualidade da evidência", "key": "C",
        "statement": "A evidência de auditoria deve ser suficiente (quanto à quantidade) "
                     "e apropriada (quanto à qualidade — relevância e confiabilidade) "
                     "para fundamentar os achados e as conclusões.",
        "justification": "Correto. Suficiência (quantidade) e adequação/apropriação "
                         "(qualidade) são os atributos exigidos da evidência.",
        "source": "ISSAI 100 — evidência suficiente e apropriada",
    },
    {
        "id": "audit-i14", "subtopic": "matriz de achados", "key": "C",
        "statement": "A matriz de achados estrutura cada achado segundo seus atributos: "
                     "situação encontrada (condição), critério, causa e efeito, além das "
                     "propostas de encaminhamento cabíveis.",
        "justification": "Correto. Condição, critério, causa e efeito são os atributos "
                         "clássicos de um achado de auditoria.",
        "source": "Atributos do achado (condição/critério/causa/efeito)",
    },
    # --- Relatórios ---
    {
        "id": "audit-i15", "subtopic": "tipos de opinião", "key": "E",
        "statement": "Na auditoria financeira, a opinião com ressalva e a opinião adversa "
                     "são sinônimos, indicando ambas a impossibilidade de o auditor "
                     "expressar qualquer opinião sobre as demonstrações contábeis.",
        "justification": "Falso. São opiniões distintas: a ressalva aponta distorções "
                         "relevantes mas não generalizadas; a adversa, distorções "
                         "relevantes e generalizadas. A impossibilidade de opinar "
                         "corresponde à abstenção (negativa) de opinião.",
        "source": "ISSAI 200 — modalidades de opinião do auditor",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def main():
    seed_common.run_cli(
        BLOCO, build(),
        "Banco curado C/E — bloco Auditoria Governamental.",
    )


if __name__ == "__main__":
    main()
