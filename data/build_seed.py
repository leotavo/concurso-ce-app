#!/usr/bin/env python3
"""Gera state.json (semente do diagnóstico E-01) e seed.js (bundle para abrir via file://)
a partir de atoms.json + items.json.

Regra de semeadura (ver README.md, rastreável ao docs/estado-dominio.md):
  nivel = NIVEL_POR_TIER[tier]  (forte=4 · A=3 · B=1), com OVERRIDES pontuais do E-01.
  pct   = nivel * 20            (estimativa inicial; vira %acerto real após a 1ª avaliação)
  box=1 · status='fila' · last_seen=null · history=[]

NÃO faz parte do runtime do app — é ferramenta de build. Idempotente: rode sempre que
atoms.json/items.json mudarem.  Uso:  python build_seed.py
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def dump(name, obj, prefix="", suffix=""):
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
        f.write(prefix)
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write(suffix)


NIVEL_POR_TIER = {"forte": 4, "A": 3, "B": 1}
# Overrides vindos de docs/estado-dominio.md (diagnóstico E-01, mais granular que o bloco):
OVERRIDES = {
    "infra-2": 2,  # redes fundamentais ~2 (estudo real, mas não do zero)
    "seg-9": 1,    # cripto-protocolo 1-2 (TLS/IPsec/IDS) — nível técnico baixo
}


def build_state(atoms, neutral=False):
    # neutral=True: semente zerada (visitante começa do zero) — usada na versão
    # pública/demo, para não expor os níveis do diagnóstico pessoal (E-01/E-02).
    state = []
    for a in atoms:
        nivel = 0 if neutral else OVERRIDES.get(a["id"], NIVEL_POR_TIER[a["tier"]])
        state.append({
            "atomId": a["id"],
            "nivel": nivel,
            "pct": nivel * 20,
            "box": 1,
            "status": "fila",
            "last_seen": None,
            "history": [],
        })
    return state


def main():
    ap = argparse.ArgumentParser(description="Gera state.json + seed.js do app.")
    ap.add_argument("--neutral", action="store_true",
                    help="semente zerada (nível 0) p/ a versão pública/demo; sem --neutral usa o diagnóstico")
    args = ap.parse_args()

    atoms = load("atoms.json")
    items = load("items.json")
    state = build_state(atoms, neutral=args.neutral)

    dump("state.json", state)
    dump(
        "seed.js",
        {"atoms": atoms, "items": items, "state": state},
        prefix="// GERADO por build_seed.py — não editar à mão. Fonte: atoms.json + items.json.\n"
               "window.__SEED__ = ",
        suffix=";\n",
    )

    # Relatório de sanidade (verificação da materialização)
    ids = [a["id"] for a in atoms]
    assert len(ids) == len(set(ids)), "IDs de átomos duplicados!"
    # Unicidade global de id de ITEM — o validador do app (data.js) só checa shape
    # por-item, então duplicatas de id passam despercebidas (ex.: ENEM Q150 2022/2023,
    # mesma questão emitida 2x numa execução do enem_adapter). Trava o gate aqui.
    item_ids = [i["id"] for i in items]
    from collections import Counter
    item_dups = {k: n for k, n in Counter(item_ids).items() if n > 1}
    assert not item_dups, f"IDs de itens duplicados: {item_dups}"
    blocos_atoms = sorted({a["bloco"] for a in atoms})
    blocos_items = {i["bloco"] for i in items}
    orfaos = blocos_items - set(blocos_atoms)
    assert not orfaos, f"Itens com bloco sem átomo correspondente: {orfaos}"

    print(f"OK{' [NEUTRAL]' if args.neutral else ''}  atoms={len(atoms)}  items={len(items)}  state={len(state)}")
    print(f"blocos ({len(blocos_atoms)}):")
    for b in blocos_atoms:
        n_at = sum(1 for a in atoms if a["bloco"] == b)
        n_it = sum(1 for i in items if i["bloco"] == b)
        print(f"  - {b:<28} átomos={n_at:>2}  itens={n_it:>2}")


if __name__ == "__main__":
    main()
