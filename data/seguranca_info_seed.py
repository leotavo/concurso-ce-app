#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
seguranca_info_seed.py — banco curado de itens C/E do bloco
"Segurança da Informação" (gap P0 #2 do plano MVP, ênfase cripto/PKI).

POR QUE ESTE SCRIPT EXISTE
--------------------------
O bloco já tinha 6 itens (seg-i1..i6: assinatura, IPsec, IDS, ISO 27001,
TLS, ameaças). O diagnóstico E-02 aponta cripto/PKI (átomo seg-9, tier=B)
como o subnível mais fraco (1-2). Estes 15 itens (seg-i7..i21) ampliam a
cobertura ponderando cripto/PKI, IAM/OAuth/OIDC, MFA, frameworks
(NIST CSF / MITRE ATT&CK / CIS), tratamento de incidentes e ataques.

Fonte estável: NIST SP 800-61/CSF, RFCs (OAuth2/OIDC/TLS), X.509/ICP,
ISO/IEC 27001-2, OWASP, LGPD. Cada item carrega `source` (quarentena de
evidência, ADR-0003). Itens curados — não gerados por API.

CONTRATO (idêntico ao validador do app — app/js/data.js:36)
-----------------------------------------------------------
{ id, bloco, subtopic, statement, key in {"C","E"}, justification, source }

INVARIANTE EXECUTÁVEL (trava o gate)
------------------------------------
validate() exige: campos obrigatórios, key in {C,E}, bloco correto,
id único (interno) e source não-vazio. Falha = SystemExit(1).

USO
---
  python seguranca_info_seed.py --dry-run
  python seguranca_info_seed.py --append-to items.json   # idempotente por id

(rode de dentro de app/data/)
"""

import argparse
import json
import sys
from collections import Counter

BLOCO = "Segurança da Informação"

ITEMS = [
    # --- Criptografia / PKI (subnível mais fraco — peso maior) ---
    {
        "id": "seg-i7", "subtopic": "criptografia simétrica vs assimétrica", "key": "E",
        "statement": "Na criptografia simétrica utiliza-se um par de chaves distintas "
                     "(pública e privada): cifra-se com a chave pública e decifra-se com "
                     "a chave privada.",
        "justification": "Falso. A simétrica usa a MESMA chave secreta para cifrar e "
                         "decifrar; o par de chaves pública/privada é característico da "
                         "criptografia assimétrica.",
        "source": "Criptografia simétrica (AES) vs assimétrica (RSA) — fundamentos",
    },
    {
        "id": "seg-i8", "subtopic": "ICP/PKI — AC e AR", "key": "C",
        "statement": "Em uma Infraestrutura de Chaves Públicas, a Autoridade "
                     "Certificadora (AC) emite e assina digitalmente os certificados, "
                     "enquanto a Autoridade de Registro (AR) realiza a identificação e a "
                     "validação dos solicitantes.",
        "justification": "Correto. Separação clássica de papéis na ICP/PKI (ex.: "
                         "ICP-Brasil): a AR valida a identidade; a AC emite/assina.",
        "source": "ICP-Brasil / PKI — papéis de AC e AR",
    },
    {
        "id": "seg-i9", "subtopic": "funções de hash", "key": "C",
        "statement": "Funções de hash criptográfico, como o SHA-256, são unidirecionais "
                     "e devem ser resistentes a colisão, não se prestando a recuperar a "
                     "mensagem original a partir do resumo.",
        "justification": "Correto. Hash é mão única (não reversível) e a resistência a "
                         "colisão é propriedade essencial.",
        "source": "Propriedades de funções de hash (NIST FIPS 180-4)",
    },
    {
        "id": "seg-i10", "subtopic": "certificado X.509", "key": "E",
        "statement": "O certificado digital no padrão X.509 contém a chave privada do "
                     "seu titular, que é distribuída para que terceiros possam cifrar "
                     "mensagens destinadas a ele.",
        "justification": "Falso. O certificado X.509 contém a chave PÚBLICA do titular; "
                         "a chave privada é secreta e jamais é distribuída.",
        "source": "X.509 — estrutura do certificado (RFC 5280)",
    },
    {
        "id": "seg-i11", "subtopic": "dados em trânsito e em repouso", "key": "C",
        "statement": "O TLS protege os dados em trânsito; a proteção dos dados em "
                     "repouso exige mecanismos adicionais, como a criptografia de disco "
                     "ou de banco de dados.",
        "justification": "Correto. São camadas distintas: TLS cobre o transporte; dados "
                         "em repouso demandam cifragem própria do armazenamento.",
        "source": "Proteção de dados em trânsito (TLS) x em repouso",
    },
    # --- Identidade e acesso (IAM/OAuth/OIDC/MFA) ---
    {
        "id": "seg-i12", "subtopic": "OAuth 2.0 vs OpenID Connect", "key": "E",
        "statement": "O OAuth 2.0 é um protocolo de autenticação que comprova a "
                     "identidade do usuário, ao passo que o OpenID Connect cuida apenas "
                     "da autorização de acesso a recursos.",
        "justification": "Falso (invertido). OAuth 2.0 é framework de AUTORIZAÇÃO; o "
                         "OpenID Connect é a camada de AUTENTICAÇÃO construída sobre o "
                         "OAuth 2.0.",
        "source": "OAuth 2.0 (RFC 6749) e OpenID Connect Core 1.0",
    },
    {
        "id": "seg-i13", "subtopic": "autenticação multifator (MFA)", "key": "C",
        "statement": "A autenticação multifator combina fatores de categorias distintas "
                     "— algo que se sabe, algo que se tem e algo que se é —, de modo que "
                     "o uso de dois fatores da mesma categoria (p. ex., duas senhas) não "
                     "caracteriza MFA.",
        "justification": "Correto. MFA exige fatores de categorias diferentes; repetir a "
                         "mesma categoria não aumenta o número de fatores.",
        "source": "NIST SP 800-63B — fatores de autenticação",
    },
    # --- Frameworks ---
    {
        "id": "seg-i14", "subtopic": "NIST Cybersecurity Framework", "key": "C",
        "statement": "Nas versões 1.x do NIST Cybersecurity Framework, o núcleo "
                     "organiza-se em cinco funções: Identificar, Proteger, Detectar, "
                     "Responder e Recuperar.",
        "justification": "Correto. O CSF 1.1 define essas cinco funções (a versão 2.0 "
                         "de 2024 acrescentou a função Governar).",
        "source": "NIST CSF 1.1 (cinco funções)",
    },
    {
        "id": "seg-i15", "subtopic": "MITRE ATT&CK", "key": "E",
        "statement": "O MITRE ATT&CK é um framework de gestão de riscos que estabelece "
                     "um conjunto mínimo de controles de segurança de implementação "
                     "obrigatória pelas organizações.",
        "justification": "Falso. O ATT&CK é uma base de conhecimento de táticas e "
                         "técnicas (TTPs) de adversários; não é catálogo de controles "
                         "obrigatórios (papel mais próximo do CIS Controls).",
        "source": "MITRE ATT&CK — base de conhecimento de TTPs",
    },
    # --- Tratamento de incidentes ---
    {
        "id": "seg-i16", "subtopic": "ciclo de tratamento de incidentes", "key": "C",
        "statement": "Segundo o NIST SP 800-61, o tratamento de incidentes compreende as "
                     "fases de preparação; detecção e análise; contenção, erradicação e "
                     "recuperação; e atividade pós-incidente (lições aprendidas).",
        "justification": "Correto. É o ciclo de quatro fases do NIST SP 800-61.",
        "source": "NIST SP 800-61 — Computer Security Incident Handling Guide",
    },
    # --- Ataques ---
    {
        "id": "seg-i17", "subtopic": "XSS vs SQL Injection", "key": "E",
        "statement": "O ataque de Cross-Site Scripting (XSS) consiste em injetar "
                     "comandos SQL para manipular o banco de dados da aplicação.",
        "justification": "Falso. Injeção de comandos SQL é SQL Injection; o XSS injeta "
                         "scripts (ex.: JavaScript) executados no navegador da vítima.",
        "source": "OWASP — XSS e SQL Injection",
    },
    {
        "id": "seg-i18", "subtopic": "DoS/DDoS", "key": "C",
        "statement": "Um ataque DDoS atinge primordialmente a disponibilidade do "
                     "serviço, sobrecarregando o alvo a partir de múltiplas origens "
                     "(botnet), e não a confidencialidade dos dados.",
        "justification": "Correto. DDoS é ataque distribuído contra a disponibilidade "
                         "(pilar do CID), tipicamente via botnet.",
        "source": "DDoS — pilar da disponibilidade (CID)",
    },
    # --- Soluções ---
    {
        "id": "seg-i19", "subtopic": "SIEM e PAM", "key": "C",
        "statement": "Uma solução SIEM centraliza e correlaciona eventos e logs de "
                     "múltiplas fontes para detecção e resposta, ao passo que o PAM "
                     "foca o controle e o monitoramento de contas privilegiadas.",
        "justification": "Correto. SIEM = correlação de eventos/logs; PAM = gestão de "
                         "acesso privilegiado. Funções complementares e distintas.",
        "source": "SIEM x PAM — funções de operação de segurança",
    },
    # --- Malware ---
    {
        "id": "seg-i20", "subtopic": "vírus vs worm", "key": "E",
        "statement": "Diferentemente do worm, que se propaga automaticamente pela rede, "
                     "o vírus de computador também se autopropaga de forma independente, "
                     "prescindindo de hospedeiro ou de execução pelo usuário.",
        "justification": "Falso. O vírus depende de um arquivo/programa hospedeiro e da "
                         "execução para se replicar; a autopropagação autônoma é "
                         "característica do worm.",
        "source": "Tipos de malware — vírus x worm",
    },
    # --- Privacidade ---
    {
        "id": "seg-i21", "subtopic": "privacy/security by default", "key": "C",
        "statement": "Pelo princípio da privacidade/segurança por padrão, sem qualquer "
                     "intervenção do titular devem ser tratados apenas os dados pessoais "
                     "estritamente necessários à finalidade, adotando-se a configuração "
                     "mais protetiva como padrão.",
        "justification": "Correto. É a ideia de privacy/security by default (minimização "
                         "e configuração default mais protetiva), alinhada à LGPD.",
        "source": "Privacy by design/default; LGPD, art. 6º (necessidade)",
    },
]


def build():
    return [dict(bloco=BLOCO, **it) for it in ITEMS]


def validate(items):
    """Invariante executável — espelha app/js/data.js:36 e trava o gate."""
    erros = []
    vistos = set()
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
    ap = argparse.ArgumentParser(description="Banco curado C/E — bloco Segurança da Informação.")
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
