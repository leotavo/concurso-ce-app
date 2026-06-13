# 📚 Estudo — app de questões C/E (Leitner)

App web estático para treino de questões **Certo/Errado** no estilo CEBRASPE,
com repetição espaçada (Leitner), mapa de domínio por bloco e filtro por fonte.
Sem backend, sem login, sem rastreio — os dados ficam no seu navegador.

## Rodar

- **Online:** GitHub Pages (veja a aba *Settings → Pages* do repositório).
- **Local:** baixe e dê duplo clique em `index.html` (funciona via `file://`,
  usando `data/seed.js` como fallback) ou sirva a pasta:
  `python -m http.server 8000` e abra `http://localhost:8000`.

## O que tem dentro

- **SPA em JavaScript puro** (sem framework): `index.html` + `js/` + `styles.css`.
- **Banco de questões** em `data/items.json` (contrato JSON simples:
  `{ id, bloco, subtopic, statement, key: "C"|"E", justification, source }`).
- **Filtro de fonte** no painel: treine com todas, só provas reais TCU 2025,
  só o exame-alvo (AUFC), só TEFC, ENEM ou itens curados.
- **Leitner + heatmap**: o progresso (níveis, caixas) vive em `localStorage`;
  exporte/importe pelo menu *Configurações*.

## Fontes das questões

| Fonte | Origem |
|---|---|
| Provas reais TCU 2025 (AUFC/TEFC) | Cadernos e gabaritos **oficiais CEBRASPE** (provas públicas) |
| ENEM | Questões públicas via API enem.dev, adaptadas para C/E |
| Curado | Itens autorais ancorados em fonte primária (leis, normas, doutrina) |

## Aviso

Projeto **educacional**, sem fins lucrativos. As questões de provas reais são
de exames **públicos** (CEBRASPE/INEP) e reproduzidas aqui apenas para estudo,
com indicação de fonte e gabarito oficial. Os direitos das provas pertencem às
respectivas bancas e órgãos. Não há vínculo com TCU, CEBRASPE ou INEP.
