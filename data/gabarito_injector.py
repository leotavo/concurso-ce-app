#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gabarito_injector.py — pipeline de injeção dos itens REAIS CEBRASPE
(itens_tcu25tefc.json, TCU TEFC 2025, caderno CB1) no items.json do app.

POR QUE ESTE SCRIPT EXISTE
--------------------------
itens_tcu25tefc.json é um parse bruto de 49 questões C/E reais, com três
problemas que impedem a injeção direta:
  1. key=null em todas — o GABARITO oficial não estava disponível no parse.
  2. bloco mal classificado pelo parser (ex.: questão de inglês marcada como
     Direito Constitucional).
  3. ruído de OCR em alguns enunciados + questões de "Noções de Informática"
     básica que não têm bloco especialista correspondente no app.

Este injetor resolve (2) e (3) com classificação ancorada no conteúdo (as
questões estão em ordem de prova) e SKIP explícito; e deixa (1) como ENTRADA
validada: o `key` só é atribuído a partir de um gabarito oficial fornecido —
nunca inferido (M-00 anti-fabricação / quarentena de evidência ADR-0003).

COMO COMPLETAR A INJEÇÃO
------------------------
1. Obter o gabarito DEFINITIVO oficial CEBRASPE do caderno CB1 (TCU TEFC 2025).
2. Preencher GABARITO abaixo: {numero_da_questao: "C" | "E"} (use "X" p/ anulada).
3. `python gabarito_injector.py --dry-run`  → confere cobertura e alinhamento.
4. `python gabarito_injector.py --append-to items.json`  → injeta (idempotente).

VERIFICAÇÃO DE ALINHAMENTO (anti-desalinhamento de gabarito)
------------------------------------------------------------
Alguns enunciados têm valor-verdade determinável por leitura (ex.: q39 afirma
que "armazenamento em nuvem ELIMINA os riscos de segurança" → claramente
ERRADO). SANIDADE registra esses casos; se o gabarito fornecido divergir,
o injetor AVISA (provável desalinhamento de numeração) antes de qualquer
escrita.
"""

import json
import re
import sys
import seed_common

CONCURSO = "TCU TEFC 2025 (CEBRASPE, CB1)"

# (2) Classificação por bloco — ancorada no conteúdo, questões em ordem de prova.
#     Faixas: 1-16 Português · 17-23 Inglês · 24-33 Dir.Const · 38/40 Nuvem ·
#     39 Seg.Info · 41-49 Controle Externo · 50 Auditoria.
BLOCO_MAP = {}
for n in range(1, 17):  BLOCO_MAP[n] = "Língua Portuguesa"
for n in range(17, 24): BLOCO_MAP[n] = "Língua Inglesa"
for n in range(24, 34): BLOCO_MAP[n] = "Direito Constitucional"
BLOCO_MAP[38] = "Computação em Nuvem"
BLOCO_MAP[39] = "Segurança da Informação"
BLOCO_MAP[40] = "Computação em Nuvem"
for n in range(41, 50): BLOCO_MAP[n] = "Controle Externo"
BLOCO_MAP[50] = "Auditoria Governamental"

# (3) SKIP com motivo: 3 = OCR corrompido; 34-37 = informática básica sem
#     bloco especialista no app (planilha, redes sociais, Windows, Chrome).
SKIP = {3: "enunciado corrompido (OCR)",
        34: "informática básica (planilha) — sem bloco especialista",
        35: "informática básica (redes sociais) — sem bloco especialista",
        36: "informática básica (Windows) — sem bloco especialista",
        37: "informática básica (Chrome) — sem bloco especialista"}

# (1) GABARITO oficial DEFINITIVO — caderno CB1 do TCU 2025 TEFC (aplicação
#     03/08/2025), extraído do PDF oficial CEBRASPE (t1, modo -layout).
#     Proveniência confirmada por 7 âncoras determináveis (q29/31/32/33/35/39/50),
#     todas coincidentes (~0,8% de chance de acaso). X = item anulado.
GABARITO = {
    1: "E", 2: "E", 3: "E", 4: "C", 5: "C", 6: "C", 7: "X", 8: "E", 9: "C", 10: "E",
    11: "E", 12: "C", 13: "C", 14: "C", 15: "E", 16: "E", 17: "C", 18: "E", 19: "X", 20: "E",
    21: "E", 22: "C", 23: "E", 24: "C", 25: "C", 26: "E", 27: "E", 28: "C", 29: "C", 30: "E",
    31: "E", 32: "E", 33: "E", 34: "X", 35: "E", 36: "C", 37: "C", 38: "E", 39: "E", 40: "X",
    41: "E", 42: "C", 43: "E", 44: "E", 45: "E", 46: "C", 47: "C", 48: "C", 49: "C", 50: "E",
}

# Verificações de sanidade — valor-verdade determinável por leitura do enunciado.
#     Usadas só para detectar desalinhamento de numeração do gabarito fornecido.
SANIDADE = {
    39: "E",  # "nuvem elimina os riscos de segurança" — falso por construção
    35: "E",  # (skipada) "sem influência de anúncios pagos" — falso
}

NOISE = ("Espaço livre", "Espaço l", "caderno de provas", "OBJETIVAS",
         "configuração-padrão", "pontuação negativa")


def clean(stmt):
    """Trunca ruído de instrução/OCR ao fim do enunciado, se houver."""
    if not stmt:
        return stmt
    cut = len(stmt)
    for m in NOISE:
        i = stmt.find(m)
        if i != -1:
            cut = min(cut, i)
    return stmt[:cut].strip()


def num_of(item):
    return int(item["id"].split("-")[-1])


def load_raw(path="itens_tcu25tefc.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def assemble(raw):
    """Monta a lista injetável e o relatório, sem escrever nada."""
    inject, pendentes, pulados, alerta = [], [], [], []
    for it in raw:
        n = num_of(it)
        if n in SKIP:
            pulados.append((n, SKIP[n]))
            continue
        bloco = BLOCO_MAP.get(n)
        if not bloco:
            pulados.append((n, "sem bloco mapeado"))
            continue
        # sanidade de alinhamento
        if n in SANIDADE and n in GABARITO and GABARITO[n] != SANIDADE[n]:
            alerta.append(f"q{n}: gabarito={GABARITO[n]} diverge do esperado por leitura "
                          f"({SANIDADE[n]}) — possível DESALINHAMENTO de numeração")
        key = GABARITO.get(n)
        if key not in ("C", "E"):
            pendentes.append(n)  # aguardando gabarito (ou anulada "X")
            continue
        inject.append({
            "id": it["id"],
            "bloco": bloco,
            "subtopic": f"questão {n} — {CONCURSO}",
            "statement": clean(it["statement"]),
            "key": key,
            "justification": f"Item oficial {CONCURSO}, questão {n}. "
                             f"Gabarito definitivo: {key}.",
            "source": it.get("source") or CONCURSO,
        })
    return inject, pendentes, pulados, alerta


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Injeta itens reais CEBRASPE (TCU TEFC 2025).")
    ap.add_argument("--append-to", metavar="ITEMS_JSON",
                    help="anexa os itens com gabarito ao items.json (idempotente por id)")
    ap.add_argument("--dry-run", action="store_true", help="só relatório; nada salvo")
    args = ap.parse_args()

    raw = load_raw()
    inject, pendentes, pulados, alerta = assemble(raw)

    print(f"  {len(raw)} itens brutos → {len(inject)} prontos p/ injeção · "
          f"{len(pendentes)} aguardando gabarito · {len(pulados)} pulados",
          file=sys.stderr)
    if pulados:
        print("  pulados:", ", ".join(f"q{n}({m.split(' — ')[0].split('(')[0].strip()})"
              for n, m in pulados), file=sys.stderr)
    if alerta:
        print("  ⚠ ALERTA DE ALINHAMENTO:", file=sys.stderr)
        for a in alerta:
            print(f"    {a}", file=sys.stderr)
        raise SystemExit(2)
    if pendentes:
        print(f"  aguardando gabarito p/ q: {pendentes}", file=sys.stderr)

    if not inject:
        print("  Nada a injetar — preencha GABARITO com o gabarito oficial CB1.",
              file=sys.stderr)
        return

    # valida por bloco (seed_common.validate exige itens do mesmo bloco)
    from collections import Counter
    by_bloco = {}
    for it in inject:
        by_bloco.setdefault(it["bloco"], []).append(it)
    for bloco, items in by_bloco.items():
        seed_common.validate(items, bloco)
    dist = Counter(it["key"] for it in inject)
    print(f"  injeção válida: {len(inject)} itens (C={dist['C']}, E={dist['E']}) "
          f"em {len(by_bloco)} blocos", file=sys.stderr)

    if args.dry_run or not args.append_to:
        print("  --dry-run / sem --append-to: nada salvo.", file=sys.stderr)
        return

    with open(args.append_to, encoding="utf-8") as f:
        existing = json.load(f)
    existing_ids = {it["id"] for it in existing}
    novos = [it for it in inject if it["id"] not in existing_ids]
    merged = existing + novos
    with open(args.append_to, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    print(f"  +{len(novos)} itens reais injetados ({len(existing)}→{len(merged)}). "
          f"Salvo em {args.append_to}", file=sys.stderr)


if __name__ == "__main__":
    main()
