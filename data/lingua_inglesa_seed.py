#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lingua_inglesa_seed.py — banco curado de itens C/E do bloco
"Língua Inglesa" (era 0 itens). 10 itens (ing-i1..i10) cobrindo os 3
átomos (compreensão de textos, itens gramaticais, formas contemporâneas).

Candidato é B2 — bloco praticamente garantido; conjunto enxuto de itens
gramaticais/vocabulares ancorados em uso padrão do inglês (tempos verbais,
modais, condicionais, voz passiva, phrasal verbs, falsos cognatos, siglas
de TI). `source` por item (ADR-0003).

OBS: alternativa de escala via `enem_adapter.py --language ingles` (ver
now.md); estes itens são um núcleo curado, independente de prova externa.

Padrão seed_common: só BLOCO + ITEMS + build().
USO: python lingua_inglesa_seed.py --dry-run | --append-to items.json
"""

import seed_common

BLOCO = "Língua Inglesa"

ITEMS = [
    {
        "id": "ing-i1", "subtopic": "present perfect continuous", "key": "C",
        "statement": "Em 'The system has been running since Monday', emprega-se o present "
                     "perfect continuous, que indica uma ação iniciada no passado e que "
                     "continua no presente.",
        "justification": "Correto. 'has been + -ing' com 'since' marca ação contínua "
                         "desde um ponto no passado até o presente.",
        "source": "Gramática inglesa — present perfect continuous",
    },
    {
        "id": "ing-i2", "subtopic": "modal verbs (must not)", "key": "E",
        "statement": "Em 'You must not deploy on Fridays', o modal 'must not' expressa "
                     "ausência de obrigação (falta de necessidade).",
        "justification": "Falso. 'must not' expressa PROIBIÇÃO; a ausência de obrigação "
                         "seria 'need not' ou 'don't have to'.",
        "source": "Gramática inglesa — modais (must not x don't have to)",
    },
    {
        "id": "ing-i3", "subtopic": "second conditional", "key": "C",
        "statement": "Em 'If the server failed, we would lose the data', tem-se o second "
                     "conditional, que expressa situação hipotética ou improvável no "
                     "presente/futuro.",
        "justification": "Correto. 'If + past simple, would + verbo' é o segundo "
                         "condicional (hipótese irreal/improvável).",
        "source": "Gramática inglesa — second conditional",
    },
    {
        "id": "ing-i4", "subtopic": "uncountable nouns", "key": "E",
        "statement": "A palavra 'information' é um substantivo contável em inglês, "
                     "admitindo a forma plural 'informations'.",
        "justification": "Falso. 'Information' é incontável (uncountable); não admite a "
                         "forma 'informations'.",
        "source": "Gramática inglesa — uncountable nouns",
    },
    {
        "id": "ing-i5", "subtopic": "phrasal verbs", "key": "C",
        "statement": "Phrasal verbs como 'set up', 'log in' e 'roll back' combinam um "
                     "verbo com uma ou mais partículas, podendo assumir sentido distinto "
                     "do verbo isolado.",
        "justification": "Correto. A partícula altera o significado, frequentemente de "
                         "forma idiomática.",
        "source": "Gramática inglesa — phrasal verbs",
    },
    {
        "id": "ing-i6", "subtopic": "falsos cognatos (eventually)", "key": "E",
        "statement": "Em textos técnicos, 'eventually' é um falso cognato que significa "
                     "'eventualmente/talvez', e não 'finalmente/por fim'.",
        "justification": "Falso. 'Eventually' significa 'finalmente/por fim'; é falso "
                         "cognato justamente porque NÃO significa 'eventualmente/talvez'.",
        "source": "Vocabulário — falsos cognatos (eventually)",
    },
    {
        "id": "ing-i7", "subtopic": "conectivos (however)", "key": "C",
        "statement": "O conectivo 'however' introduz uma ideia de contraste ou oposição "
                     "em relação ao enunciado anterior.",
        "justification": "Correto. 'However' é marcador de contraste/concessão.",
        "source": "Coesão textual — linking words (however)",
    },
    {
        "id": "ing-i8", "subtopic": "voz passiva", "key": "C",
        "statement": "Em 'The vulnerability was patched by the team', usa-se a voz "
                     "passiva, em que o foco recai sobre a ação sofrida pelo sujeito e o "
                     "agente é introduzido por 'by'.",
        "justification": "Correto. 'be + particípio + by + agente' caracteriza a passive "
                         "voice.",
        "source": "Gramática inglesa — passive voice",
    },
    {
        "id": "ing-i9", "subtopic": "siglas de TI (API)", "key": "E",
        "statement": "Em textos de TI, a sigla 'API' significa 'Automated Programming "
                     "Interface'.",
        "justification": "Falso. API significa 'Application Programming Interface'.",
        "source": "Vocabulário técnico — API",
    },
    {
        "id": "ing-i10", "subtopic": "formas contemporâneas (abreviações)", "key": "C",
        "statement": "Na comunicação técnica contemporânea, abreviações como 'FYI' (for "
                     "your information) e 'ASAP' (as soon as possible) são amplamente "
                     "empregadas em e-mails e mensagens.",
        "justification": "Correto. São abreviações usuais do inglês corporativo/técnico.",
        "source": "Inglês contemporâneo — abreviações (FYI, ASAP)",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def main():
    seed_common.run_cli(
        BLOCO, build(),
        "Banco curado C/E - bloco Língua Inglesa.",
    )


if __name__ == "__main__":
    main()
