#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
contratacoes_ti_seed.py — aprofunda o bloco "Contratações de TI" (tinha 3
itens; era o mais raso, 0,5 item/átomo). +12 itens (contrat-i4..i15):
ETP/TR, IN SGD 01/2019 x 94/2022, papéis de fiscalização, SLA, remuneração
por resultado, PDTIC, Lei 14.133, gestão de riscos, SaaS, parcelamento, LGPD.

Fonte: Lei 14.133/2021, IN SGD/ME 01/2019 e 94/2022, LGPD. `source` por
item (ADR-0003). Padrão seed_common.
USO: python contratacoes_ti_seed.py --dry-run | --append-to items.json
"""

import seed_common

BLOCO = "Contratações de TI"

ITEMS = [
    {
        "id": "contrat-i4", "subtopic": "Estudo Técnico Preliminar", "key": "C",
        "statement": "O Estudo Técnico Preliminar (ETP) é etapa de planejamento que "
                     "evidencia a necessidade da contratação e fundamenta a solução "
                     "escolhida, precedendo o Termo de Referência.",
        "justification": "Correto. O ETP antecede e embasa o TR, demonstrando a "
                         "viabilidade e a solução adequada.",
        "source": "Lei 14.133/2021, art. 18, §1º; IN SGD 01/2019",
    },
    {
        "id": "contrat-i5", "subtopic": "IN SGD 01/2019 x 94/2022", "key": "E",
        "statement": "A IN SGD/ME nº 94/2022 disciplina a fase de planejamento das "
                     "contratações de TIC, ao passo que a IN SGD nº 01/2019 trata da "
                     "gestão e da fiscalização contratual.",
        "justification": "Falso (invertido). A IN SGD 01/2019 trata do processo de "
                         "contratação/planejamento; a IN SGD 94/2022 trata da gestão e "
                         "fiscalização dos contratos de TIC.",
        "source": "IN SGD 01/2019 (planejamento) e IN SGD 94/2022 (gestão)",
    },
    {
        "id": "contrat-i6", "subtopic": "papéis de fiscalização", "key": "C",
        "statement": "Na execução dos contratos de TI, distinguem-se o gestor do "
                     "contrato e os fiscais técnico, administrativo e requisitante, com "
                     "atribuições próprias.",
        "justification": "Correto. A normativa separa gestão e fiscalização em papéis "
                         "com responsabilidades específicas.",
        "source": "IN SGD 94/2022 — papéis de gestão e fiscalização",
    },
    {
        "id": "contrat-i7", "subtopic": "ordem ETP/TR", "key": "E",
        "statement": "O Termo de Referência deve ser elaborado antes e "
                     "independentemente do Estudo Técnico Preliminar, que é facultativo "
                     "e posterior à contratação.",
        "justification": "Falso. O ETP precede o TR e fundamenta a contratação; o TR é "
                         "elaborado a partir do ETP.",
        "source": "Lei 14.133/2021 — sequência ETP → TR",
    },
    {
        "id": "contrat-i8", "subtopic": "SLA / níveis de serviço", "key": "C",
        "statement": "O Acordo de Nível de Serviço (SLA/ANS) define metas mensuráveis de "
                     "qualidade do serviço contratado, podendo vincular o pagamento ao "
                     "desempenho efetivamente aferido.",
        "justification": "Correto. O ANS atrela remuneração a indicadores de "
                         "desempenho/qualidade.",
        "source": "Contratações de TIC — Acordo de Níveis de Serviço",
    },
    {
        "id": "contrat-i9", "subtopic": "remuneração por resultado", "key": "E",
        "statement": "Nas contratações de TIC, é recomendável remunerar a contratada por "
                     "postos de trabalho alocados (homem-hora), e não por resultados ou "
                     "entregas mensuráveis.",
        "justification": "Falso. A orientação é remunerar por RESULTADOS/serviços "
                         "mensuráveis; a contratação por posto de trabalho/mão de obra é "
                         "desestimulada e, em regra, vedada.",
        "source": "IN SGD — vedação à remuneração por mão de obra",
    },
    {
        "id": "contrat-i10", "subtopic": "PDTIC", "key": "C",
        "statement": "O Plano Diretor de Tecnologia da Informação e Comunicação (PDTIC) "
                     "alinha as contratações de TI às necessidades e à estratégia do "
                     "órgão.",
        "justification": "Correto. As contratações de TIC devem estar previstas e "
                         "alinhadas ao PDTIC.",
        "source": "Governança de TIC — PDTIC",
    },
    {
        "id": "contrat-i11", "subtopic": "fase de planejamento (Lei 14.133)", "key": "E",
        "statement": "Na Lei 14.133/2021, a fase de planejamento da contratação é "
                     "dispensável para serviços de TI, bastando a elaboração do contrato.",
        "justification": "Falso. O planejamento é fase obrigatória, incluindo ETP, "
                         "termo de referência e gestão de riscos.",
        "source": "Lei 14.133/2021 — fases da contratação",
    },
    {
        "id": "contrat-i12", "subtopic": "gestão de riscos", "key": "C",
        "statement": "O gerenciamento de riscos da contratação identifica e trata "
                     "riscos do processo e da gestão contratual, sendo desenvolvido ao "
                     "longo das fases da contratação.",
        "justification": "Correto. A análise/mapa de riscos acompanha o ciclo da "
                         "contratação (planejamento, seleção e gestão).",
        "source": "Lei 14.133/2021; IN SGD — gestão de riscos",
    },
    {
        "id": "contrat-i13", "subtopic": "modelo SaaS", "key": "E",
        "statement": "No modelo SaaS, o órgão contratante assume a responsabilidade por "
                     "gerenciar a infraestrutura, o sistema operacional e as atualizações "
                     "da aplicação.",
        "justification": "Falso. No SaaS o provedor gerencia infraestrutura, SO e "
                         "aplicação; o órgão apenas consome o software e administra seus "
                         "dados/acessos.",
        "source": "Modelos de serviço em nuvem — SaaS",
    },
    {
        "id": "contrat-i14", "subtopic": "parcelamento", "key": "C",
        "statement": "Em regra, a contratação deve ser parcelada quando técnica e "
                     "economicamente viável, para ampliar a competitividade, vedada a "
                     "fragmentação que descaracterize a modalidade exigível.",
        "justification": "Correto. O parcelamento amplia a competição, sem permitir o "
                         "fracionamento indevido da despesa.",
        "source": "Lei 14.133/2021 — parcelamento do objeto",
    },
    {
        "id": "contrat-i15", "subtopic": "LGPD na contratação", "key": "E",
        "statement": "A LGPD não se aplica às contratações de TI da Administração "
                     "Pública, por ser norma voltada exclusivamente ao setor privado.",
        "justification": "Falso. A LGPD aplica-se também ao poder público; contratações "
                         "que envolvam tratamento de dados pessoais devem observá-la.",
        "source": "Lei 13.709/2018 (LGPD) — aplicação ao setor público",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def main():
    seed_common.run_cli(BLOCO, build(), "Banco curado C/E - bloco Contratações de TI.")


if __name__ == "__main__":
    main()
