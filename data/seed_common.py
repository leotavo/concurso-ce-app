#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
seed_common.py — núcleo compartilhado dos geradores de itens C/E curados.

POR QUE ESTE MÓDULO EXISTE
--------------------------
Os seeds por bloco (controle_externo_seed.py, seguranca_info_seed.py,
auditoria_gov_seed.py, nuvem_seed.py, direito_const_seed.py, …) replicavam
verbatim a mesma `validate()` e a mesma `main()` (CLI --dry-run/--out/--append-to).
A regra de três já havia passado (6 cópias). Este módulo extrai o invariante e o
CLI; cada seed mantém só o que varia: `BLOCO`, a lista `ITEMS` e `build()`.

CONTRATO (idêntico ao validador do app — app/js/data.js:36)
-----------------------------------------------------------
Cada item: { id, bloco, subtopic, statement, key in {"C","E"}, justification }
O campo extra `source` é ignorado pelo app, mas serve à quarentena de evidência
(ADR-0003): cada asserção aponta seu fundamento.

Comportamento observável preservado byte-a-byte (refactor puro).
"""

import argparse
import json
import sys
from collections import Counter


def validate(items, bloco):
    """Invariante executável. Espelha app/js/data.js:36 e trava o gate.

    Falha (SystemExit(1)) se: campo obrigatório ausente/vazio, key fora de
    {C,E}, bloco divergente de `bloco`, id duplicado (interno) ou source vazio.
    Retorna `items` quando o invariante é satisfeito.
    """
    erros, vistos = [], set()
    for i, it in enumerate(items):
        rot = it.get("id") or f"#{i}"
        for campo in ("id", "bloco", "subtopic", "statement", "key", "justification"):
            if not it.get(campo):
                erros.append(f"{rot}: campo obrigatório ausente/vazio: {campo}")
        if it.get("key") not in ("C", "E"):
            erros.append(f"{rot}: key inválida ({it.get('key')!r}); deve ser 'C' ou 'E'")
        if it.get("bloco") != bloco:
            erros.append(f"{rot}: bloco {it.get('bloco')!r} != {bloco!r}")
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


def run_cli(bloco, items, descricao):
    """CLI compartilhado: argparse (--out/--append-to/--dry-run), resumo C/E,
    append idempotente por id e escrita (ensure_ascii=False, indent=2).

    Valida `items` (via validate) antes de qualquer escrita. Idêntico ao
    comportamento histórico de cada main() de seed.
    """
    ap = argparse.ArgumentParser(description=descricao)
    ap.add_argument("--out", default="-", help="arquivo de saída (padrão: stdout)")
    ap.add_argument("--append-to", metavar="ITEMS_JSON",
                    help="anexa a um items.json existente (idempotente por id)")
    ap.add_argument("--dry-run", action="store_true", help="valida e resume; nada é salvo")
    args = ap.parse_args()

    items = validate(items, bloco)
    dist = Counter(it["key"] for it in items)
    print(f"  {len(items)} itens válidos — bloco {bloco!r} "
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
