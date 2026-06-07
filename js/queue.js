// queue.js — fila priorizada (materializa plano-diario.md / ADR-0010):
//   1) vencidos primeiro (Leitner)  2) esforço 🔴→🟡→🟢  3) interleaving pesado/leve (zipper).
(function (App) {
  'use strict';

  var ESFORCO_RANK = { alto: 0, medio: 1, baixo: 2 };
  var PESO_RANK = { alto: 0, medio: 1, baixo: 2 };

  // pesado = precisa aprender (tier A/B); leve = forte (verificar/manutenção).
  function isHeavy(atom) { return atom.tier === 'A' || atom.tier === 'B'; }

  function sortKey(atom, state, now) {
    var overdue = App.leitner.daysUntilDue(state, now); // null = nunca visto
    var od = (overdue === null) ? 0 : overdue;          // mais negativo = mais atrasado, vem antes
    return [
      ESFORCO_RANK[atom.esforco] != null ? ESFORCO_RANK[atom.esforco] : 9,
      od,
      PESO_RANK[atom.peso] != null ? PESO_RANK[atom.peso] : 9,
      atom.id
    ];
  }

  function cmp(a, b) {
    for (var i = 0; i < a.k.length; i++) {
      if (a.k[i] < b.k[i]) return -1;
      if (a.k[i] > b.k[i]) return 1;
    }
    return 0;
  }

  function zipper(heavy, light) {
    var out = [], i = 0, j = 0;
    while (i < heavy.length || j < light.length) {
      if (i < heavy.length) out.push(heavy[i++]);
      if (j < light.length) out.push(light[j++]);
    }
    return out;
  }

  function build(atoms, store, now) {
    now = now || new Date();
    var cands = atoms
      .filter(function (a) { var s = store.get(a.id); return !s || s.status !== 'fechado'; })
      .map(function (a) { var c = { atom: a, state: store.get(a.id), k: null }; c.k = sortKey(a, c.state, now); return c; });

    var due = cands.filter(function (c) { return App.leitner.isDue(c.state, now); }).sort(cmp);
    var future = cands.filter(function (c) { return !App.leitner.isDue(c.state, now); }).sort(cmp);

    function zip(group) {
      return zipper(
        group.filter(function (c) { return isHeavy(c.atom); }),
        group.filter(function (c) { return !isHeavy(c.atom); })
      );
    }

    return zip(due).concat(zip(future)).map(function (c) { return c.atom; });
  }

  function next(atoms, store, now) { return build(atoms, store, now)[0] || null; }

  function size(atoms, store) {
    return atoms.filter(function (a) { var s = store.get(a.id); return !s || s.status !== 'fechado'; }).length;
  }

  App.queue = { build: build, next: next, size: size, isHeavy: isHeavy };
})(window.App = window.App || {});
