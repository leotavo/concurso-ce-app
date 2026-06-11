#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
eng_dados_seed.py — aprofunda o bloco "Engenharia de Dados" (tinha 6 itens).
+9 itens (eng-dados-i7..i15): SQL joins, CAP, índices, star/snowflake,
formatos colunares, Data Mesh, mensageria, SCD, linhagem.

Fonte: fundamentos de BD/SQL, sistemas distribuídos, modelagem dimensional,
arquitetura de dados. `source` por item (ADR-0003). Padrão seed_common.
USO: python eng_dados_seed.py --dry-run | --append-to items.json
"""

import seed_common

BLOCO = "Engenharia de Dados"

ITEMS = [
    {
        "id": "eng-dados-i7", "subtopic": "SQL joins", "key": "C",
        "statement": "Em SQL, o INNER JOIN retorna apenas as linhas com correspondência "
                     "em ambas as tabelas, enquanto o LEFT JOIN retorna todas as linhas "
                     "da tabela à esquerda, preenchendo com NULL onde não há "
                     "correspondência à direita.",
        "justification": "Correto. INNER = interseção; LEFT = todas da esquerda + "
                         "correspondências (NULL quando ausentes).",
        "source": "SQL — tipos de junção (INNER/LEFT)",
    },
    {
        "id": "eng-dados-i8", "subtopic": "teorema CAP", "key": "E",
        "statement": "Pelo teorema CAP, um sistema distribuído pode garantir "
                     "simultaneamente consistência, disponibilidade e tolerância a "
                     "particionamento, sem qualquer trade-off.",
        "justification": "Falso. Na presença de partição de rede, há trade-off entre "
                         "consistência e disponibilidade; não se garantem as três "
                         "propriedades plenamente ao mesmo tempo.",
        "source": "Sistemas distribuídos — teorema CAP",
    },
    {
        "id": "eng-dados-i9", "subtopic": "índices", "key": "C",
        "statement": "Um índice sobre uma coluna acelera as consultas de leitura por "
                     "aquela coluna, mas adiciona custo às operações de escrita "
                     "(inserção, atualização e exclusão).",
        "justification": "Correto. Índices melhoram leitura à custa de overhead de "
                         "manutenção na escrita.",
        "source": "Bancos de dados — índices (trade-off leitura/escrita)",
    },
    {
        "id": "eng-dados-i10", "subtopic": "star x snowflake", "key": "E",
        "statement": "No modelo estrela (star schema), as tabelas de dimensão são "
                     "altamente normalizadas e decompostas em múltiplas subtabelas.",
        "justification": "Falso. No star schema as dimensões são desnormalizadas; a "
                         "normalização das dimensões caracteriza o snowflake schema.",
        "source": "Modelagem dimensional — star x snowflake",
    },
    {
        "id": "eng-dados-i11", "subtopic": "formatos colunares", "key": "C",
        "statement": "Formatos colunares como Parquet e ORC favorecem consultas "
                     "analíticas (OLAP), pois leem apenas as colunas necessárias e "
                     "comprimem melhor dados homogêneos.",
        "justification": "Correto. O armazenamento por coluna reduz I/O analítico e "
                         "melhora compressão.",
        "source": "Formatos de dados — Parquet/ORC (colunar)",
    },
    {
        "id": "eng-dados-i12", "subtopic": "Data Mesh", "key": "E",
        "statement": "Data Mesh é uma tecnologia de banco de dados centralizado que "
                     "substitui o data warehouse por um único repositório monolítico.",
        "justification": "Falso. Data Mesh é uma abordagem sociotécnica descentralizada "
                         "(dados como produto, propriedade por domínio), não uma "
                         "tecnologia centralizada.",
        "source": "Arquitetura de dados — Data Mesh",
    },
    {
        "id": "eng-dados-i13", "subtopic": "mensageria/streaming", "key": "C",
        "statement": "Em arquiteturas de streaming, o Apache Kafka atua como plataforma "
                     "de mensageria distribuída baseada em log particionado, com "
                     "produtores e consumidores desacoplados.",
        "justification": "Correto. Kafka é um log distribuído particionado que desacopla "
                         "produção e consumo de eventos.",
        "source": "Streaming — Apache Kafka",
    },
    {
        "id": "eng-dados-i14", "subtopic": "SCD (dimensões)", "key": "E",
        "statement": "Uma dimensão do tipo SCD Type 1 preserva todo o histórico de "
                     "alterações, criando uma nova versão de registro a cada mudança.",
        "justification": "Falso. O SCD Type 1 sobrescreve o valor (sem histórico); a "
                         "preservação histórica com versionamento é o SCD Type 2.",
        "source": "Modelagem — Slowly Changing Dimensions (Type 1 x 2)",
    },
    {
        "id": "eng-dados-i15", "subtopic": "linhagem de dados", "key": "C",
        "statement": "A linhagem de dados (data lineage) rastreia a origem e as "
                     "transformações sofridas pelos dados ao longo do pipeline, apoiando "
                     "auditoria e qualidade.",
        "justification": "Correto. Lineage documenta o caminho fim-a-fim do dado, "
                         "essencial à governança e à auditoria.",
        "source": "Governança de dados — linhagem (lineage)",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def main():
    seed_common.run_cli(BLOCO, build(), "Banco curado C/E - bloco Engenharia de Dados.")


if __name__ == "__main__":
    main()
