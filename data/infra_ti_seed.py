#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
infra_ti_seed.py — aprofunda o bloco "Infraestrutura de TI" (tinha 6 itens
do banco diagnóstico). +9 itens (infra-i7..i15) cobrindo subtópicos ainda
descobertos: roteamento (OSPF/BGP), STP, DNS/DHCP, RAID, RPO/RTO, AD/LDAP,
firewall stateful, HA/failover, hiperconvergência.

Fonte: RFCs/padrões de redes, conceitos de armazenamento e alta
disponibilidade. `source` por item (ADR-0003). Padrão seed_common.
USO: python infra_ti_seed.py --dry-run | --append-to items.json
"""

import seed_common

BLOCO = "Infraestrutura de TI"

ITEMS = [
    {
        "id": "infra-i7", "subtopic": "roteamento OSPF/BGP", "key": "C",
        "statement": "O OSPF é um protocolo de roteamento interno (IGP) do tipo "
                     "estado de enlace (link-state), baseado no algoritmo de Dijkstra; "
                     "o BGP é o protocolo de roteamento entre sistemas autônomos que "
                     "sustenta a Internet.",
        "justification": "Correto. OSPF = IGP link-state (Dijkstra/SPF); BGP = EGP "
                         "interdomínio (path-vector).",
        "source": "Redes — OSPF (RFC 2328) e BGP (RFC 4271)",
    },
    {
        "id": "infra-i8", "subtopic": "STP", "key": "E",
        "statement": "O protocolo Spanning Tree (STP) cria múltiplos caminhos ativos "
                     "simultâneos entre switches para somar a largura de banda agregada "
                     "da rede.",
        "justification": "Falso. O STP previne loops de camada 2 bloqueando caminhos "
                         "redundantes e mantendo um único caminho ativo por vez.",
        "source": "Redes — Spanning Tree Protocol (IEEE 802.1D)",
    },
    {
        "id": "infra-i9", "subtopic": "DNS/DHCP", "key": "C",
        "statement": "O DHCP atribui dinamicamente endereços IP e parâmetros de rede "
                     "aos hosts, enquanto o DNS resolve nomes de domínio em endereços IP.",
        "justification": "Correto. DHCP automatiza endereçamento; DNS faz a resolução "
                         "nome→IP.",
        "source": "Redes — DHCP (RFC 2131) e DNS (RFC 1035)",
    },
    {
        "id": "infra-i10", "subtopic": "RAID", "key": "E",
        "statement": "O RAID 0 (espelhamento) replica integralmente os dados em dois ou "
                     "mais discos, tolerando a falha de um disco sem perda de dados.",
        "justification": "Falso. RAID 0 é striping (sem redundância) e não tolera falha; "
                         "o espelhamento é o RAID 1.",
        "source": "Armazenamento — níveis RAID 0/1/5",
    },
    {
        "id": "infra-i11", "subtopic": "RPO/RTO", "key": "C",
        "statement": "O RPO (Recovery Point Objective) define a perda máxima tolerável "
                     "de dados, em tempo, enquanto o RTO (Recovery Time Objective) "
                     "define o tempo máximo aceitável para restabelecer o serviço.",
        "justification": "Correto. RPO mede dados (ponto de recuperação); RTO mede "
                         "tempo de retomada.",
        "source": "Continuidade — RPO x RTO",
    },
    {
        "id": "infra-i12", "subtopic": "AD/LDAP/Kerberos", "key": "C",
        "statement": "O Active Directory usa o protocolo LDAP para consulta ao diretório "
                     "e o Kerberos como mecanismo padrão de autenticação dentro do "
                     "domínio.",
        "justification": "Correto. AD expõe LDAP para diretório e autentica via Kerberos.",
        "source": "Serviços de diretório — AD, LDAP, Kerberos",
    },
    {
        "id": "infra-i13", "subtopic": "firewall stateful", "key": "E",
        "statement": "Um firewall stateless (filtro de pacotes sem estado) acompanha o "
                     "estado das conexões TCP e decide com base no contexto da sessão.",
        "justification": "Falso. Acompanhar o estado da conexão é característica do "
                         "firewall stateful; o stateless decide pacote a pacote, sem "
                         "contexto de sessão.",
        "source": "Segurança de rede — firewall stateful x stateless",
    },
    {
        "id": "infra-i14", "subtopic": "alta disponibilidade", "key": "C",
        "statement": "Em um cluster de alta disponibilidade ativo-passivo, o nó passivo "
                     "assume a carga (failover) quando o nó ativo falha, reduzindo o "
                     "tempo de indisponibilidade.",
        "justification": "Correto. O failover para o nó em espera sustenta a "
                         "disponibilidade do serviço.",
        "source": "Alta disponibilidade — cluster ativo-passivo / failover",
    },
    {
        "id": "infra-i15", "subtopic": "hiperconvergência", "key": "E",
        "statement": "A infraestrutura hiperconvergente (HCI) separa fisicamente "
                     "computação, armazenamento e rede em silos de hardware dedicados e "
                     "gerenciados isoladamente.",
        "justification": "Falso. A HCI integra computação, armazenamento e rede por "
                         "software sobre hardware commodity, com gestão unificada.",
        "source": "Arquitetura de infraestrutura — HCI",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def main():
    seed_common.run_cli(BLOCO, build(), "Banco curado C/E - bloco Infraestrutura de TI.")


if __name__ == "__main__":
    main()
