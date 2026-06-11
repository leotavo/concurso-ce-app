#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
admin_publica_seed.py — banco curado de itens C/E do bloco
"Administração Pública" (era 0 itens). 15 itens (admpub-i1..i15)
cobrindo os 7 átomos.

Fonte estável: teorias da administração (clássica, relações humanas,
burocracia weberiana), evolução da adm. pública brasileira (DASP 1936,
reforma gerencial 1995/MARE), funções administrativas (PODC), motivação
(Maslow, Herzberg), BPM/BPMN, PMBOK/Scrum, ESG. `source` por item (ADR-0003).

Padrão seed_common: este arquivo mantém só BLOCO + ITEMS + build();
validate()/CLI vêm de seed_common.
USO: python admin_publica_seed.py --dry-run | --append-to items.json
"""

import seed_common

BLOCO = "Administração Pública"

ITEMS = [
    {
        "id": "admpub-i1", "subtopic": "abordagem clássica", "key": "E",
        "statement": "A abordagem clássica da administração, de Taylor e Fayol, enfatiza "
                     "as relações humanas e a motivação como fatores centrais da "
                     "produtividade.",
        "justification": "Falso. A escola clássica foca tarefas, estrutura e eficiência; "
                         "as relações humanas e a motivação são objeto da Escola de "
                         "Relações Humanas (Elton Mayo).",
        "source": "Teorias da administração — clássica x relações humanas",
    },
    {
        "id": "admpub-i2", "subtopic": "burocracia weberiana", "key": "C",
        "statement": "A teoria burocrática de Max Weber assenta-se na racionalidade, na "
                     "impessoalidade, na hierarquia, na formalização de normas e na "
                     "seleção por mérito profissional.",
        "justification": "Correto. São características centrais do tipo ideal burocrático "
                         "weberiano.",
        "source": "Max Weber — modelo burocrático",
    },
    {
        "id": "admpub-i3", "subtopic": "evolução da adm. pública brasileira", "key": "C",
        "statement": "No Brasil, o modelo burocrático teve marco na criação do DASP "
                     "(1936), enquanto o modelo gerencial ganhou impulso com a reforma "
                     "do Estado de 1995 (Plano Diretor / MARE).",
        "justification": "Correto. DASP marca a burocratização; o Plano Diretor da "
                         "Reforma do Aparelho do Estado (1995) inaugura o gerencialismo.",
        "source": "Reforma administrativa brasileira (DASP 1936; MARE 1995)",
    },
    {
        "id": "admpub-i4", "subtopic": "Nova Gestão Pública", "key": "E",
        "statement": "A Nova Gestão Pública (gerencialismo) caracteriza-se pelo controle "
                     "rígido de processos e procedimentos, em detrimento da avaliação de "
                     "resultados e do foco no cidadão.",
        "justification": "Falso. A NGP enfatiza resultados, eficiência e foco no "
                         "cidadão-usuário; o controle rígido de processos é traço do "
                         "modelo burocrático.",
        "source": "Nova Gestão Pública (gerencialismo)",
    },
    {
        "id": "admpub-i5", "subtopic": "funções administrativas (PODC)", "key": "C",
        "statement": "No ciclo PODC, as funções administrativas são planejamento, "
                     "organização, direção e controle.",
        "justification": "Correto. PODC é o ciclo clássico das funções administrativas.",
        "source": "Funções administrativas — PODC",
    },
    {
        "id": "admpub-i6", "subtopic": "ciclo administrativo", "key": "E",
        "statement": "No ciclo administrativo, a função de controle antecede o "
                     "planejamento, pois é ela que define os objetivos a serem "
                     "perseguidos pela organização.",
        "justification": "Falso. O planejamento define os objetivos e inicia o ciclo; o "
                         "controle é a etapa final, que compara resultados com os "
                         "padrões planejados.",
        "source": "Ciclo PODC — ordem das funções",
    },
    {
        "id": "admpub-i7", "subtopic": "teoria dos dois fatores (Herzberg)", "key": "C",
        "statement": "Segundo a teoria dos dois fatores de Herzberg, os fatores "
                     "higiênicos (salário, condições de trabalho) evitam a insatisfação, "
                     "mas são os fatores motivacionais (reconhecimento, realização) que "
                     "efetivamente motivam.",
        "justification": "Correto. Higiênicos previnem a insatisfação; motivacionais "
                         "geram satisfação/motivação.",
        "source": "Herzberg — teoria dos dois fatores",
    },
    {
        "id": "admpub-i8", "subtopic": "hierarquia de necessidades (Maslow)", "key": "E",
        "statement": "Na hierarquia de Maslow, as necessidades de autorrealização "
                     "situam-se na base da pirâmide e devem ser satisfeitas antes das "
                     "necessidades fisiológicas.",
        "justification": "Falso. As fisiológicas estão na base; a autorrealização ocupa "
                         "o topo da pirâmide.",
        "source": "Maslow — hierarquia de necessidades",
    },
    {
        "id": "admpub-i9", "subtopic": "gestão de processos (BPM/BPMN)", "key": "C",
        "statement": "No gerenciamento de processos de negócio (BPM), a notação BPMN é "
                     "amplamente usada para modelar o fluxo de atividades, e o "
                     "mapeamento AS-IS representa o processo em seu estado atual.",
        "justification": "Correto. BPMN modela processos; AS-IS é o estado atual "
                         "(TO-BE é o desejado).",
        "source": "BPM — BPMN e mapeamento AS-IS/TO-BE",
    },
    {
        "id": "admpub-i10", "subtopic": "conceito de projeto (PMBOK)", "key": "E",
        "statement": "Segundo o PMBOK, um projeto é um esforço contínuo e repetitivo "
                     "destinado a manter operações em regime permanente.",
        "justification": "Falso. Projeto é um esforço TEMPORÁRIO que gera produto, "
                         "serviço ou resultado ÚNICO; o esforço contínuo e repetitivo "
                         "caracteriza operações/processos.",
        "source": "PMBOK — definição de projeto",
    },
    {
        "id": "admpub-i11", "subtopic": "Scrum (ágil)", "key": "C",
        "statement": "No framework Scrum, o trabalho é organizado em sprints (iterações "
                     "de duração fixa), com os papéis de Product Owner, Scrum Master e "
                     "time de desenvolvimento.",
        "justification": "Correto. São os elementos centrais do Scrum (sprints + três "
                         "responsabilidades).",
        "source": "Scrum Guide",
    },
    {
        "id": "admpub-i12", "subtopic": "ESG", "key": "C",
        "statement": "A sigla ESG designa critérios ambientais (Environmental), sociais "
                     "(Social) e de governança (Governance) utilizados para avaliar a "
                     "sustentabilidade e o impacto das organizações.",
        "justification": "Correto. ESG = Environmental, Social and Governance.",
        "source": "ESG — Environmental, Social, Governance",
    },
    {
        "id": "admpub-i13", "subtopic": "departamentalização", "key": "E",
        "statement": "A departamentalização funcional agrupa as atividades por produtos "
                     "ou por clientes, sendo incompatível com a especialização por "
                     "funções como produção, finanças e marketing.",
        "justification": "Falso. A departamentalização funcional agrupa por FUNÇÃO "
                         "(produção, finanças, marketing); agrupar por produto ou cliente "
                         "são outros critérios de departamentalização.",
        "source": "Departamentalização — critérios",
    },
    {
        "id": "admpub-i14", "subtopic": "PDCA", "key": "C",
        "statement": "O ciclo PDCA (Plan-Do-Check-Act) é uma ferramenta de melhoria "
                     "contínua aplicável à gestão de processos e à gestão da qualidade.",
        "justification": "Correto. PDCA é o ciclo de melhoria contínua (Deming).",
        "source": "Ciclo PDCA (Deming)",
    },
    {
        "id": "admpub-i15", "subtopic": "estilos de liderança", "key": "E",
        "statement": "Liderança autocrática e liderança situacional são sinônimos, pois "
                     "ambas pressupõem que o líder adote sempre o mesmo estilo, "
                     "independentemente da maturidade dos liderados.",
        "justification": "Falso. A liderança situacional ADAPTA o estilo ao nível de "
                         "maturidade dos liderados; a autocrática é um estilo fixo e "
                         "centralizador. Não são sinônimos.",
        "source": "Liderança — autocrática x situacional (Hersey-Blanchard)",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def main():
    seed_common.run_cli(
        BLOCO, build(),
        "Banco curado C/E - bloco Administração Pública.",
    )


if __name__ == "__main__":
    main()
