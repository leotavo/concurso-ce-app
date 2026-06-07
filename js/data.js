// data.js — carrega o contrato (atoms/items/state).
// Prefere fetch dos .json (quando servido por http); cai no window.__SEED__ (data/seed.js) em file://.
(function (App) {
  'use strict';

  var FILES = { atoms: 'data/atoms.json', items: 'data/items.json', state: 'data/state.json' };

  function fetchJson(path) {
    return fetch(path, { cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status + ' em ' + path);
      return r.json();
    });
  }

  function fromFetch() {
    return Promise.all([fetchJson(FILES.atoms), fetchJson(FILES.items), fetchJson(FILES.state)])
      .then(function (a) { return { atoms: a[0], items: a[1], state: a[2] }; });
  }

  function fromSeed() {
    if (!window.__SEED__) throw new Error('Sem dados: fetch falhou e data/seed.js não foi carregado.');
    var s = window.__SEED__;
    return { atoms: s.atoms, items: s.items, state: s.state };
  }

  function validate(b) {
    if (!b || !Array.isArray(b.atoms) || !Array.isArray(b.items) || !Array.isArray(b.state)) {
      throw new Error('Contrato inválido: atoms/items/state precisam ser listas.');
    }
    b.atoms.forEach(function (a, i) {
      if (!a.id || !a.bloco || !a.tier || !a.esforco) {
        throw new Error('Átomo #' + i + ' sem campo obrigatório (id/bloco/tier/esforco).');
      }
    });
    b.items.forEach(function (it, i) {
      if (!it.id || !it.bloco || !it.statement || (it.key !== 'C' && it.key !== 'E')) {
        throw new Error('Item #' + i + ' inválido (id/bloco/statement/key C|E).');
      }
    });
    return b;
  }

  function load() {
    return fromFetch().catch(function () { return fromSeed(); }).then(validate);
  }

  // Índice de itens C/E por bloco — o bloco é a chave de junção com os átomos.
  function itemsByBloco(items) {
    var map = {};
    items.forEach(function (it) { (map[it.bloco] = map[it.bloco] || []).push(it); });
    return map;
  }

  // Lista ordenada e única de blocos, preservando a ordem de aparição nos átomos.
  function blocos(atoms) {
    var seen = {}, out = [];
    atoms.forEach(function (a) { if (!seen[a.bloco]) { seen[a.bloco] = 1; out.push(a.bloco); } });
    return out;
  }

  App.data = { load: load, validate: validate, itemsByBloco: itemsByBloco, blocos: blocos, FILES: FILES };
})(window.App = window.App || {});
