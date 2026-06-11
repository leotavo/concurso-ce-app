#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gestao_ti_seed.py — aprofunda o bloco "Gestão de TI" (tinha 3 itens).
+9 itens (gestao-ti-i4..i12): ITIL 4 (SVS, práticas, certifica pessoas),
COBIT 2019 (EDM x APO/BAI/DSS/MEA), ágeis (Scrum, Kanban, XP), DevOps.

Fonte: ITIL 4, COBIT 2019, Scrum Guide, métodos ágeis. `source` por item
(ADR-0003). Padrão seed_common.
USO: python gestao_ti_seed.py --dry-run | --append-to items.json
"""

import seed_common

BLOCO = "Gestão de TI"

ITEMS = [
    {
        "id": "gestao-ti-i4", "subtopic": "ITIL 4 — SVS e dimensões", "key": "C",
        "statement": "No ITIL 4, o Sistema de Valor de Serviço (SVS) descreve como os "
                     "componentes da organização cooperam para criar valor; as quatro "
                     "dimensões incluem organizações e pessoas, informação e tecnologia, "
                     "parceiros e fornecedores, e fluxos de valor e processos.",
        "justification": "Correto. SVS + as quatro dimensões do gerenciamento de "
                         "serviços do ITIL 4.",
        "source": "ITIL 4 — SVS e quatro dimensões",
    },
    {
        "id": "gestao-ti-i5", "subtopic": "COBIT 2019 — domínios", "key": "E",
        "statement": "No COBIT 2019, o domínio EDM (Evaluate, Direct and Monitor) é de "
                     "gestão, enquanto os domínios APO, BAI, DSS e MEA são de governança.",
        "justification": "Falso (invertido). O EDM é o domínio de GOVERNANÇA; APO, BAI, "
                         "DSS e MEA compõem a GESTÃO.",
        "source": "COBIT 2019 — governança (EDM) x gestão (APO/BAI/DSS/MEA)",
    },
    {
        "id": "gestao-ti-i6", "subtopic": "ITIL — incidente x problema", "key": "C",
        "statement": "No ITIL 4, o gerenciamento de incidentes visa restaurar o serviço "
                     "o mais rápido possível, ao passo que o gerenciamento de problemas "
                     "busca a causa-raiz para evitar recorrências.",
        "justification": "Correto. Incidente = restabelecer serviço; problema = "
                         "eliminar a causa-raiz.",
        "source": "ITIL 4 — práticas de incidente e problema",
    },
    {
        "id": "gestao-ti-i7", "subtopic": "Scrum — papéis", "key": "E",
        "statement": "No Scrum, o Scrum Master é o responsável por priorizar o backlog "
                     "do produto e maximizar o valor entregue ao negócio.",
        "justification": "Falso. Priorizar o Product Backlog e maximizar o valor é "
                         "responsabilidade do Product Owner; o Scrum Master facilita o "
                         "processo e remove impedimentos.",
        "source": "Scrum Guide — responsabilidades (PO x SM)",
    },
    {
        "id": "gestao-ti-i8", "subtopic": "Kanban", "key": "C",
        "statement": "O Kanban enfatiza a visualização do fluxo de trabalho e a "
                     "limitação do trabalho em progresso (WIP) para reduzir gargalos e "
                     "aumentar a vazão.",
        "justification": "Correto. Visualizar o fluxo e limitar o WIP são práticas "
                         "centrais do Kanban.",
        "source": "Método Kanban — WIP e fluxo",
    },
    {
        "id": "gestao-ti-i9", "subtopic": "COBIT x ITIL", "key": "E",
        "statement": "O COBIT 2019 é um framework de gerenciamento de serviços de TI no "
                     "nível operacional, enquanto o ITIL é voltado exclusivamente à "
                     "governança corporativa de TI.",
        "justification": "Falso (focos trocados). O COBIT trata de governança e gestão "
                         "corporativa de TI; o ITIL foca o gerenciamento de serviços de "
                         "TI (mais operacional).",
        "source": "COBIT (governança/gestão) x ITIL (serviços)",
    },
    {
        "id": "gestao-ti-i10", "subtopic": "Extreme Programming (XP)", "key": "C",
        "statement": "A Programação Extrema (XP) preconiza práticas como programação em "
                     "par, integração contínua e desenvolvimento orientado a testes "
                     "(TDD).",
        "justification": "Correto. Pair programming, CI e TDD são práticas centrais do "
                         "XP.",
        "source": "Métodos ágeis — Extreme Programming",
    },
    {
        "id": "gestao-ti-i11", "subtopic": "ITIL — certificação", "key": "E",
        "statement": "O ITIL 4 certifica organizações (e não pessoas) quanto à "
                     "maturidade de seus processos de gerenciamento de serviços.",
        "justification": "Falso. O ITIL certifica PESSOAS (profissionais); não há "
                         "certificação ITIL da organização.",
        "source": "ITIL 4 — esquema de certificação (pessoas)",
    },
    {
        "id": "gestao-ti-i12", "subtopic": "ágil e DevOps", "key": "C",
        "statement": "Métodos ágeis e DevOps são complementares: a agilidade foca a "
                     "entrega iterativa de valor, e o DevOps integra desenvolvimento e "
                     "operações para acelerar e estabilizar as entregas.",
        "justification": "Correto. Ágil e DevOps se reforçam — iteração de valor + "
                         "integração dev/ops e automação.",
        "source": "Ágil e DevOps — complementaridade",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def main():
    seed_common.run_cli(BLOCO, build(), "Banco curado C/E - bloco Gestão de TI.")


if __name__ == "__main__":
    main()
