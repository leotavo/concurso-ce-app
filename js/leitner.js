// leitner.js — revisão espaçada: caixas 1..5 com intervalos 1/3/7/21/45 dias.
// "Vencido" = nunca visto (last_seen null) OU hoje >= last_seen + intervalo[box].
(function (App) {
  'use strict';

  var INTERVALS = { 1: 1, 2: 3, 3: 7, 4: 21, 5: 45 };

  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function toISO(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function todayISO(now) { return toISO(now || new Date()); }
  function parseISO(s) { var p = String(s).split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function midnight(d) { return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
  function addDays(d, n) { var r = new Date(d.getTime()); r.setDate(r.getDate() + n); return r; }

  function dueDate(s) {
    if (!s || !s.last_seen) return null; // nunca visto → vence agora
    return addDays(parseISO(s.last_seen), INTERVALS[s.box || 1] || 1);
  }

  // dias até vencer (negativo = atrasado). null = nunca visto.
  function daysUntilDue(s, now) {
    var dd = dueDate(s);
    if (!dd) return null;
    return Math.round((midnight(dd) - midnight(now || new Date())) / 86400000);
  }

  function isDue(s, now) {
    if (!s || !s.last_seen) return true;
    return daysUntilDue(s, now) <= 0;
  }

  function promote(box) { return Math.min(5, (box || 1) + 1); }
  function demote() { return 1; }

  App.leitner = {
    INTERVALS: INTERVALS, todayISO: todayISO, dueDate: dueDate,
    daysUntilDue: daysUntilDue, isDue: isDue, promote: promote, demote: demote
  };
})(window.App = window.App || {});
