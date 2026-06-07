// grade.js — correção C/E, atualização de nível/pct/box/status e métricas de domínio.
// Regras de ADR-0010: APRENDER (gap) sobe nível ao passar; VERIFICAR (forte) fecha ao passar
// ou vira APRENDER ao falhar. Limiar de aprovação = 80%.
(function (App) {
  'use strict';

  var PESO_W = { alto: 3, medio: 2, baixo: 1 };
  var APROVACAO = 80;

  // Tipo do bloco no runner: VERIFICAR (forte e ainda não rebaixado) vs APRENDER.
  function blockType(atom, state) {
    if (state && state.status === 'aprendendo') return 'APRENDER'; // verificar que falhou já virou aprender
    return atom.tier === 'forte' ? 'VERIFICAR' : 'APRENDER';
  }

  // Avaliação C/E: res = { correct, total }.
  function applyResult(atom, state, res, now) {
    var s = state || App.store.ensure(atom.id);
    var total = res.total || 0, correct = res.correct || 0;
    var pct = total ? Math.round(correct / total * 100) : 0;
    var passed = pct >= APROVACAO;
    var type = blockType(atom, s);

    s.pct = pct;
    s.box = passed ? App.leitner.promote(s.box) : App.leitner.demote();
    s.last_seen = App.leitner.todayISO(now);
    s.history = s.history || [];
    s.history.push({ date: s.last_seen, result: passed ? 'acerto' : 'erro', pct: pct });

    if (type === 'VERIFICAR') {
      if (passed) { s.status = 'fechado'; s.nivel = Math.max(s.nivel, 4); }
      else { s.status = 'aprendendo'; s.nivel = Math.min(s.nivel, 3); } // gap exposto
    } else { // APRENDER
      if (passed) { s.nivel = Math.min(5, s.nivel + 1); s.status = s.nivel >= 4 ? 'fechado' : 'aprendendo'; }
      else { s.status = 'aprendendo'; } // box=1 já força revisão próxima
    }
    App.store.set(atom.id, s);
    return s;
  }

  // Resposta aberta (autoavaliação ou rubrica LLM): score 0..5.
  function applyOpen(atom, state, score, now) {
    var s = state || App.store.ensure(atom.id);
    score = Math.max(0, Math.min(5, Math.round(score)));
    var passed = score >= 4;
    s.nivel = score;
    s.pct = score * 20;
    s.box = passed ? App.leitner.promote(s.box) : App.leitner.demote();
    s.last_seen = App.leitner.todayISO(now);
    s.history = s.history || [];
    s.history.push({ date: s.last_seen, result: passed ? 'acerto' : 'erro', score: score });
    s.status = passed ? 'fechado' : 'aprendendo';
    App.store.set(atom.id, s);
    return s;
  }

  // % de domínio geral, ponderado pelo peso do átomo.
  function domainPct(atoms, store) {
    var num = 0, den = 0;
    atoms.forEach(function (a) {
      var w = PESO_W[a.peso] || 1, s = store.get(a.id);
      num += (s ? s.nivel : 0) * w; den += 5 * w;
    });
    return den ? Math.round(num / den * 100) : 0;
  }

  // Nível médio (0..5) de um bloco — para a cor/intensidade do heatmap.
  function blockLevel(atoms, store, bloco) {
    var xs = atoms.filter(function (a) { return a.bloco === bloco; });
    if (!xs.length) return 0;
    var sum = xs.reduce(function (acc, a) { var s = store.get(a.id); return acc + (s ? s.nivel : 0); }, 0);
    return sum / xs.length;
  }

  App.grade = {
    blockType: blockType, applyResult: applyResult, applyOpen: applyOpen,
    domainPct: domainPct, blockLevel: blockLevel, PESO_W: PESO_W, APROVACAO: APROVACAO
  };
})(window.App = window.App || {});
