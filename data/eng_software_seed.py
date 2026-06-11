#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
eng_software_seed.py — aprofunda o bloco "Engenharia de Software" (tinha 6
itens). +9 itens (eng-soft-i7..i15): SOLID, microsserviços/DB-per-service,
OAuth2/JWT, REST stateless, Kubernetes, testes, CQRS, observabilidade,
DevSecOps.

Fonte: princípios de design, arquitetura distribuída, DevOps/segurança.
`source` por item (ADR-0003). Padrão seed_common.
USO: python eng_software_seed.py --dry-run | --append-to items.json
"""

import seed_common

BLOCO = "Engenharia de Software"

ITEMS = [
    {
        "id": "eng-soft-i7", "subtopic": "SOLID (SRP)", "key": "C",
        "statement": "O princípio da responsabilidade única (SRP), do conjunto SOLID, "
                     "estabelece que uma classe deve ter um único motivo para mudar.",
        "justification": "Correto. SRP: uma classe, uma responsabilidade/razão de "
                         "mudança.",
        "source": "Design OO — princípios SOLID (SRP)",
    },
    {
        "id": "eng-soft-i8", "subtopic": "microsserviços e dados", "key": "E",
        "statement": "Em uma arquitetura de microsserviços bem desenhada, os serviços "
                     "compartilham um único banco de dados central para garantir "
                     "consistência forte entre eles.",
        "justification": "Falso. O padrão recomendado é database-per-service (cada "
                         "serviço com seu próprio banco); o banco compartilhado é "
                         "anti-padrão que acopla os serviços.",
        "source": "Microsserviços — database per service",
    },
    {
        "id": "eng-soft-i9", "subtopic": "OAuth2/JWT", "key": "C",
        "statement": "O OAuth 2.0 delega autorização por meio de tokens de acesso, e o "
                     "JWT é um formato de token autocontido e assinado, frequentemente "
                     "usado para transportar claims.",
        "justification": "Correto. OAuth2 = autorização delegada; JWT = token "
                         "autocontido/assinado para claims.",
        "source": "Segurança de aplicações — OAuth 2.0 e JWT",
    },
    {
        "id": "eng-soft-i10", "subtopic": "REST stateless", "key": "E",
        "statement": "Uma API REST que mantém o estado de sessão do cliente no servidor "
                     "entre requisições adere ao princípio de ausência de estado "
                     "(statelessness) do REST.",
        "justification": "Falso. O REST exige statelessness: cada requisição é "
                         "autossuficiente; manter estado de sessão no servidor viola o "
                         "princípio.",
        "source": "Arquitetura web — restrições REST (stateless)",
    },
    {
        "id": "eng-soft-i11", "subtopic": "Kubernetes (pod)", "key": "C",
        "statement": "No Kubernetes, o pod é a menor unidade implantável e pode conter "
                     "um ou mais contêineres que compartilham rede e armazenamento.",
        "justification": "Correto. O pod é a unidade básica de implantação; contêineres "
                         "no mesmo pod compartilham namespace de rede e volumes.",
        "source": "Orquestração — Kubernetes (pod)",
    },
    {
        "id": "eng-soft-i12", "subtopic": "níveis de teste", "key": "E",
        "statement": "O teste de integração verifica isoladamente a menor unidade de "
                     "código (uma função ou método), sem dependências externas.",
        "justification": "Falso. Testar a menor unidade isolada é o teste unitário; o "
                         "teste de integração verifica a interação entre componentes/"
                         "módulos.",
        "source": "Qualidade — pirâmide de testes (unitário x integração)",
    },
    {
        "id": "eng-soft-i13", "subtopic": "CQRS", "key": "C",
        "statement": "O padrão CQRS separa o modelo de escrita (comandos) do modelo de "
                     "leitura (consultas), permitindo otimizá-los de forma independente.",
        "justification": "Correto. Command Query Responsibility Segregation separa "
                         "leitura e escrita em modelos distintos.",
        "source": "Padrões de arquitetura — CQRS",
    },
    {
        "id": "eng-soft-i14", "subtopic": "observabilidade", "key": "E",
        "statement": "Logs, métricas e traces são redundantes em observabilidade, "
                     "bastando coletar apenas um deles para diagnosticar qualquer falha.",
        "justification": "Falso. São os três pilares complementares da observabilidade; "
                         "cada um dá uma perspectiva distinta e necessária.",
        "source": "Observabilidade — logs, métricas e traces",
    },
    {
        "id": "eng-soft-i15", "subtopic": "DevSecOps", "key": "C",
        "statement": "O DevSecOps integra a segurança ao longo do pipeline de entrega "
                     "(shift-left), automatizando verificações como SAST e análise de "
                     "dependências em vez de relegá-las ao fim do processo.",
        "justification": "Correto. DevSecOps antecipa a segurança no pipeline, com "
                         "testes automatizados desde cedo.",
        "source": "DevSecOps — shift-left security",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def main():
    seed_common.run_cli(BLOCO, build(), "Banco curado C/E - bloco Engenharia de Software.")


if __name__ == "__main__":
    main()
