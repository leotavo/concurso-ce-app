# Dados — contrato JSON do app

O app é uma **camada fina** sobre três coleções. Toda a verdade de domínio vive aqui; **nada** é
hard-coded no código (regra de ouro). Trocar este trio por outro válido faz o app funcionar com
qualquer concurso, sem tocar no `js/`.

## Arquivos

| Arquivo | Origem | Conteúdo |
|---|---|---|
| `atoms.json` | **à mão**, de [../../docs/edital-distrinchado-niveis.md](../../docs/edital-distrinchado-niveis.md) | 130 átomos (1 por item numerado do edital) |
| `items.json` | **à mão**, de [../../docs/banco-itens-diagnostico.md](../../docs/banco-itens-diagnostico.md) | 36 itens C/E (6 blocos de TI) |
| `state.json` | **gerado** por `build_seed.py` (semente do E-01) | 1 linha de estado por átomo |
| `seed.js`    | **gerado** por `build_seed.py` | `window.__SEED__` = bundle p/ abrir via `file://` |
| `build_seed.py` | — | ferramenta de build (NÃO é runtime). `python build_seed.py` |

> `atoms.json`/`items.json` são as **fontes** que se editam à mão. `state.json`/`seed.js` são
> **derivados** — rode `python build_seed.py` após qualquer mudança nas fontes. O app prefere `fetch`
> dos `.json` (quando servido por http) e cai no `seed.js` quando aberto por duplo clique (`file://`).

## Contrato

```jsonc
// atoms.json
{ "id":"infra-2", "bloco":"Infraestrutura de TI", "disciplina":"TI",
  "atom":"Redes e comunicação (...)", "tier":"B", "esforco":"alto", "peso":"alto" }
// items.json  (bloco = chave de junção com atoms; não há atomId)
{ "id":"infra-i1", "bloco":"Infraestrutura de TI", "statement":"...", "key":"E",
  "subtopic":"TCP/IP", "justification":"..." }
// state.json  (persistido em localStorage; export/import)
{ "atomId":"infra-2", "nivel":2, "pct":40, "box":1, "status":"fila",
  "last_seen":null, "history":[] }
```

## Taxonomia canônica de `bloco` (17)

`bloco` é a **chave de junção** atoms↔items. As seções do edital são canônicas; os itens do banco
diagnóstico são reapontados para elas:

| Seção do banco de itens | → bloco canônico (átomos) |
|---|---|
| Engenharia de Software | Engenharia de Software |
| Redes, Infraestrutura e SO | Infraestrutura de TI |
| Ciência de Dados e IA | Inteligência Artificial |
| Banco de Dados e Eng. de Dados | Engenharia de Dados |
| Segurança da Informação | Segurança da Informação |
| Governança e Gestão de TI | Gestão de TI · Contratações de TI (itens de ETP/TR/INs) |

**6 dos 17 blocos têm itens C/E.** Os demais (9 de Básicos + Computação em Nuvem) usam fallback no
runner: recall manual, **gerar C/E via LLM** (modo manual) ou resposta aberta.

## Regras de mapeamento (fonte → atributo)

Marcador de esforço no edital → `tier`/`esforco`/`nivel` semente:

| Marcador | tier | esforco | nivel (semente) | tipo de bloco no app |
|:--:|:--:|:--:|:--:|:--|
| 🔴 | `B` | `alto` | 1 | APRENDER (estudo real, Tier-B) |
| 🟡 | `A` | `medio` | 3 | APRENDER (fixar a forma, Tier-A) |
| 🟢 | `forte` | `baixo` | 4 | VERIFICAR (avaliação primeiro) |

**Overrides de `nivel`** (de [../../docs/estado-dominio.md](../../docs/estado-dominio.md), E-01): `infra-2` (redes) = 2 · `seg-9` (cripto) = 1.

**`peso`** (pesa no % de domínio): `alto` em blocos de alta incidência (Língua Portuguesa, Controle
Externo, Direito Constitucional, Direito Administrativo, Infraestrutura de TI, Segurança da Informação);
`medio` no resto. Editorial e ajustável.
