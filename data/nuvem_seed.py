#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
nuvem_seed.py — banco curado de itens C/E do bloco "Computação em Nuvem"
(P1, era 0 itens). 15 itens (nuvem-i1..i15) cobrindo os 10 átomos.

Fonte estável: NIST SP 800-145 (definição/características essenciais e
modelos), modelo de responsabilidade compartilhada, Zero Trust (NIST
SP 800-207), IaC/CI-CD, FinOps, data lake x warehouse, normas de nuvem
no governo federal (IN SGD/ME). `source` por item (ADR-0003).

CONTRATO: { id, bloco, subtopic, statement, key in {C,E}, justification, source }
INVARIANTE: validate() trava o gate (ver app/js/data.js:36). SystemExit(1) se falhar.
USO: python nuvem_seed.py --dry-run | --append-to items.json   (rode de app/data/)
"""

import argparse
import json
import sys
from collections import Counter

BLOCO = "Computação em Nuvem"

ITEMS = [
    {
        "id": "nuvem-i1", "subtopic": "modelo IaaS", "key": "C",
        "statement": "No modelo IaaS, o provedor gerencia a infraestrutura física e a "
                     "camada de virtualização, enquanto o cliente responde pelo sistema "
                     "operacional, middleware e aplicações.",
        "justification": "Correto. No IaaS a fronteira de responsabilidade fica na "
                         "virtualização: o cliente assume do SO para cima.",
        "source": "NIST SP 800-145 — modelos de serviço (IaaS)",
    },
    {
        "id": "nuvem-i2", "subtopic": "modelo SaaS", "key": "E",
        "statement": "No SaaS, cabe ao cliente gerenciar e atualizar o sistema "
                     "operacional e o runtime sobre os quais a aplicação é executada.",
        "justification": "Falso. No SaaS o provedor gerencia toda a pilha até a "
                         "aplicação; o cliente apenas a utiliza e configura dados/acessos.",
        "source": "NIST SP 800-145 — modelos de serviço (SaaS)",
    },
    {
        "id": "nuvem-i3", "subtopic": "elasticidade", "key": "C",
        "statement": "A elasticidade rápida é a capacidade de provisionar e liberar "
                     "recursos de forma automática conforme a demanda, ajustando a "
                     "capacidade em ambos os sentidos.",
        "justification": "Correto. É uma das características essenciais da nuvem segundo "
                         "o NIST (rapid elasticity).",
        "source": "NIST SP 800-145 — características essenciais",
    },
    {
        "id": "nuvem-i4", "subtopic": "características essenciais (NIST)", "key": "E",
        "statement": "Segundo o NIST, o autosserviço sob demanda e o amplo acesso à rede "
                     "não constituem características essenciais da computação em nuvem.",
        "justification": "Falso. As cinco características essenciais do NIST são justamente "
                         "autosserviço sob demanda, amplo acesso à rede, agrupamento de "
                         "recursos, elasticidade rápida e serviço medido.",
        "source": "NIST SP 800-145 — cinco características essenciais",
    },
    {
        "id": "nuvem-i5", "subtopic": "serverless / FaaS", "key": "C",
        "statement": "Em uma arquitetura serverless (FaaS), o código é executado em "
                     "resposta a eventos, com o provedor gerenciando a alocação de "
                     "recursos e cobrando pelo consumo efetivo de execução.",
        "justification": "Correto. Serverless abstrai o servidor e adota cobrança por "
                         "uso/execução, com escalonamento gerenciado pelo provedor.",
        "source": "Arquitetura serverless / FaaS",
    },
    {
        "id": "nuvem-i6", "subtopic": "contêineres vs VMs", "key": "E",
        "statement": "Contêineres e máquinas virtuais são equivalentes, pois ambos "
                     "incluem um sistema operacional convidado completo e não "
                     "compartilham o kernel do host.",
        "justification": "Falso. Contêineres compartilham o kernel do host e não "
                         "carregam um SO convidado completo; isso os torna mais leves que "
                         "as VMs.",
        "source": "Contêineres (compartilham kernel) x máquinas virtuais",
    },
    {
        "id": "nuvem-i7", "subtopic": "responsabilidade compartilhada", "key": "C",
        "statement": "No modelo de responsabilidade compartilhada, a segurança 'da' "
                     "nuvem (infraestrutura) cabe ao provedor, e a segurança 'na' nuvem "
                     "(dados, configurações e gestão de acessos) cabe ao cliente.",
        "justification": "Correto. É a divisão clássica de responsabilidades entre "
                         "provedor e cliente.",
        "source": "Modelo de responsabilidade compartilhada",
    },
    {
        "id": "nuvem-i8", "subtopic": "Zero Trust", "key": "E",
        "statement": "O modelo Zero Trust pressupõe que o tráfego originado dentro do "
                     "perímetro da rede corporativa é inerentemente confiável e dispensa "
                     "verificação.",
        "justification": "Falso. O Zero Trust nega a confiança implícita ('never trust, "
                         "always verify'), exigindo verificação contínua independentemente "
                         "da origem do tráfego.",
        "source": "NIST SP 800-207 — Zero Trust Architecture",
    },
    {
        "id": "nuvem-i9", "subtopic": "IaC (Terraform)", "key": "C",
        "statement": "A Infraestrutura como Código (IaC), com ferramentas como o "
                     "Terraform, descreve recursos de forma declarativa e versionável, "
                     "favorecendo provisionamento reproduzível e idempotente.",
        "justification": "Correto. IaC declarativa permite versionar e reaplicar a "
                         "configuração com resultado idempotente.",
        "source": "Infraestrutura como Código (IaC) / Terraform",
    },
    {
        "id": "nuvem-i10", "subtopic": "CI/CD — delivery vs deployment", "key": "E",
        "statement": "Na pipeline de CI/CD, a Entrega Contínua (Continuous Delivery) "
                     "implica obrigatoriamente a implantação automática de toda alteração "
                     "diretamente em produção, sem qualquer aprovação.",
        "justification": "Falso. Isso descreve a Implantação Contínua (Continuous "
                         "Deployment). A Entrega Contínua deixa a versão pronta para "
                         "deploy, admitindo uma aprovação/gate manual.",
        "source": "CI/CD — Continuous Delivery x Continuous Deployment",
    },
    {
        "id": "nuvem-i11", "subtopic": "FinOps", "key": "C",
        "statement": "FinOps é a prática de gestão financeira da nuvem que promove "
                     "responsabilização sobre custos e colaboração entre engenharia, "
                     "finanças e negócio para otimizar o gasto.",
        "justification": "Correto. FinOps integra times para dar visibilidade e "
                         "accountability ao custo de nuvem.",
        "source": "FinOps Foundation — princípios",
    },
    {
        "id": "nuvem-i12", "subtopic": "data lake", "key": "E",
        "statement": "Um data lake armazena exclusivamente dados estruturados modelados "
                     "previamente em esquema (schema-on-write), não comportando dados "
                     "brutos não estruturados.",
        "justification": "Falso. O data lake adota schema-on-read e armazena dados "
                         "brutos estruturados, semiestruturados e não estruturados; o "
                         "schema-on-write é típico do data warehouse.",
        "source": "Data lake (schema-on-read) x data warehouse",
    },
    {
        "id": "nuvem-i13", "subtopic": "balanceamento de carga", "key": "C",
        "statement": "O balanceamento de carga distribui as requisições entre múltiplas "
                     "instâncias, aumentando a disponibilidade e viabilizando a "
                     "escalabilidade horizontal (scale out).",
        "justification": "Correto. Distribuir carga entre réplicas sustenta alta "
                         "disponibilidade e o crescimento horizontal.",
        "source": "Balanceamento de carga / escalabilidade horizontal",
    },
    {
        "id": "nuvem-i14", "subtopic": "multicloud", "key": "C",
        "statement": "A estratégia multicloud consiste no uso de serviços de mais de um "
                     "provedor de nuvem pública, podendo reduzir a dependência de "
                     "fornecedor (vendor lock-in) ao custo de maior complexidade "
                     "operacional.",
        "justification": "Correto. Multicloud mitiga lock-in e aumenta resiliência, "
                         "porém eleva a complexidade de gestão e integração.",
        "source": "Estratégia multicloud — trade-offs",
    },
    {
        "id": "nuvem-i15", "subtopic": "nuvem no governo federal", "key": "E",
        "statement": "A computação em nuvem no governo federal brasileiro é vedada por "
                     "norma para qualquer dado público, inexistindo regulamentação que "
                     "discipline a contratação de serviços de nuvem pela Administração.",
        "justification": "Falso. A contratação de nuvem pela Administração é admitida e "
                         "disciplinada (p. ex. normas da Secretaria de Governo Digital), "
                         "com requisitos de segurança e classificação da informação.",
        "source": "IN SGD/ME — contratação de nuvem no governo federal",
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
    ap = argparse.ArgumentParser(description="Banco curado C/E — bloco Computação em Nuvem.")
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
