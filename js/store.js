// store.js — estado vivo por átomo, persistido em localStorage. Export/import. Semeado do contrato.
// A verdade viva é o localStorage; state.json/seed.js são só a semente inicial.
(function (App) {
  'use strict';

  var KEY = 'concurso:state:v1';
  var map = {}; // atomId -> stateRow

  function defaults() { return { nivel: 0, pct: 0, box: 1, status: 'fila', last_seen: null, history: [] }; }
  function clone(x) { return JSON.parse(JSON.stringify(x)); }

  function persist() {
    try { localStorage.setItem(KEY, JSON.stringify(all())); }
    catch (e) { console.warn('Falha ao persistir estado (modo privado/cota?):', e); }
  }

  function index(arr) {
    map = {};
    (arr || []).forEach(function (s) { if (s && s.atomId) map[s.atomId] = s; });
  }

  // Usa o localStorage se existir; senão semeia do contrato. Garante 1 linha por átomo.
  function init(seedState, atoms) {
    var raw = null;
    try { raw = localStorage.getItem(KEY); } catch (e) {}
    if (raw) { try { index(JSON.parse(raw)); } catch (e) { index(clone(seedState)); } }
    else { index(clone(seedState)); }
    if (atoms) atoms.forEach(function (a) { ensure(a.id); });
    persist();
    return all();
  }

  function ensure(atomId) {
    if (!map[atomId]) { var d = defaults(); d.atomId = atomId; map[atomId] = d; }
    return map[atomId];
  }

  function get(atomId) { return map[atomId]; }
  function all() { return Object.keys(map).map(function (k) { return map[k]; }); }

  function set(atomId, partial) {
    var s = ensure(atomId);
    Object.keys(partial).forEach(function (k) { if (k !== 'atomId') s[k] = partial[k]; });
    persist();
    return s;
  }

  function replaceAll(stateArray) {
    if (!Array.isArray(stateArray)) throw new Error('Import inválido: esperado um array de estado.');
    index(clone(stateArray));
    persist();
    return all();
  }

  function reset(seedState, atoms) {
    try { localStorage.removeItem(KEY); } catch (e) {}
    return init(seedState, atoms);
  }

  function exportJson() { return JSON.stringify(all(), null, 2); }

  App.store = {
    init: init, ensure: ensure, get: get, all: all, set: set,
    replaceAll: replaceAll, reset: reset, exportJson: exportJson, KEY: KEY
  };
})(window.App = window.App || {});
