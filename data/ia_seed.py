#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ia_seed.py — aprofunda o bloco "Inteligência Artificial" (tinha 6 itens).
+9 itens (ia-i7..i15): reforço, supervisão, CNN/RNN, LLM/alucinação,
regularização, métricas em base desbalanceada, embeddings, gradiente, XAI/LGPD.

Fonte: fundamentos de ML/DL/PLN, MLOps, IA responsável. `source` por item
(ADR-0003). Padrão seed_common.
USO: python ia_seed.py --dry-run | --append-to items.json
"""

import seed_common

BLOCO = "Inteligência Artificial"

ITEMS = [
    {
        "id": "ia-i7", "subtopic": "aprendizado por reforço", "key": "C",
        "statement": "No aprendizado por reforço, um agente aprende uma política de "
                     "ações por tentativa e erro, maximizando uma recompensa acumulada "
                     "ao interagir com o ambiente.",
        "justification": "Correto. RL otimiza política via recompensa em interação "
                         "agente-ambiente.",
        "source": "Aprendizado de máquina — reinforcement learning",
    },
    {
        "id": "ia-i8", "subtopic": "aprendizado não supervisionado", "key": "E",
        "statement": "O aprendizado não supervisionado utiliza dados rotulados (com a "
                     "resposta correta) para treinar o modelo a prever uma saída-alvo.",
        "justification": "Falso. Dados rotulados caracterizam o aprendizado "
                         "SUPERVISIONADo; o não supervisionado opera sobre dados não "
                         "rotulados (ex.: clustering).",
        "source": "Aprendizado de máquina — supervisionado x não supervisionado",
    },
    {
        "id": "ia-i9", "subtopic": "CNN/RNN/transformers", "key": "C",
        "statement": "As redes neurais convolucionais (CNN) são especialmente eficazes "
                     "em visão computacional, enquanto arquiteturas recorrentes "
                     "(RNN/LSTM) e transformers lidam bem com dados sequenciais.",
        "justification": "Correto. CNN para grades espaciais (imagens); RNN/LSTM e "
                         "transformers para sequências.",
        "source": "Deep learning — CNN, RNN/LSTM, transformers",
    },
    {
        "id": "ia-i10", "subtopic": "LLM/alucinação", "key": "E",
        "statement": "Os grandes modelos de linguagem (LLMs) baseados em transformers "
                     "são determinísticos e incapazes de gerar informação factualmente "
                     "incorreta (alucinações).",
        "justification": "Falso. LLMs podem alucinar (gerar conteúdo plausível porém "
                         "incorreto) e, em geral, amostram de forma probabilística — não "
                         "são determinísticos nem isentos de erro factual.",
        "source": "IA generativa — alucinação em LLMs",
    },
    {
        "id": "ia-i11", "subtopic": "regularização", "key": "C",
        "statement": "Técnicas de regularização, como L1/L2 e dropout, reduzem o "
                     "overfitting ao penalizar a complexidade do modelo ou desativar "
                     "neurônios durante o treinamento.",
        "justification": "Correto. Regularização limita a capacidade efetiva do modelo, "
                         "melhorando a generalização.",
        "source": "Aprendizado de máquina — regularização (L1/L2, dropout)",
    },
    {
        "id": "ia-i12", "subtopic": "métricas em base desbalanceada", "key": "E",
        "statement": "Em uma base de dados altamente desbalanceada, a acurácia é a "
                     "métrica mais confiável para avaliar o desempenho de um "
                     "classificador.",
        "justification": "Falso. Em bases desbalanceadas a acurácia engana (um modelo "
                         "trivial parece bom); preferem-se precisão, revocação, F1 e "
                         "AUC-ROC.",
        "source": "Avaliação de modelos — métricas em classes desbalanceadas",
    },
    {
        "id": "ia-i13", "subtopic": "embeddings (PLN)", "key": "C",
        "statement": "Em processamento de linguagem natural, embeddings representam "
                     "palavras ou textos como vetores densos em um espaço onde a "
                     "proximidade reflete similaridade semântica.",
        "justification": "Correto. Embeddings capturam semântica por proximidade "
                         "vetorial.",
        "source": "PLN — word/text embeddings",
    },
    {
        "id": "ia-i14", "subtopic": "gradiente descendente", "key": "E",
        "statement": "O algoritmo de gradiente descendente busca maximizar a função de "
                     "perda (loss) do modelo a cada iteração do treinamento.",
        "justification": "Falso. O gradiente descendente MINIMIZA a função de perda, "
                         "ajustando os parâmetros na direção oposta ao gradiente.",
        "source": "Otimização — gradiente descendente",
    },
    {
        "id": "ia-i15", "subtopic": "explicabilidade/LGPD", "key": "C",
        "statement": "A explicabilidade (XAI), com técnicas como SHAP e LIME, é "
                     "especialmente relevante no setor público pela exigência de "
                     "transparência e por implicações de proteção de dados (LGPD).",
        "justification": "Correto. Decisões automatizadas no setor público demandam "
                         "explicabilidade e aderência à LGPD.",
        "source": "IA responsável — XAI (SHAP/LIME) e LGPD",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def main():
    seed_common.run_cli(BLOCO, build(), "Banco curado C/E - bloco Inteligência Artificial.")


if __name__ == "__main__":
    main()
