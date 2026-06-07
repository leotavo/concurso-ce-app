// app.js — bootstrap, roteador por hash, tema claro/escuro e ação "próximo bloco".
(function (App) {
  'use strict';

  App.ctx = null; // { atoms, items, itemsByBloco, blocos, seedState }
  var THEME_KEY = 'concurso:theme';

  function initTheme() {
    var saved = null; try { saved = localStorage.getItem(THEME_KEY); } catch (e) {}
    var prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    setTheme(saved || (prefersDark ? 'dark' : 'light'));
  }
  function setTheme(t) {
    document.documentElement.setAttribute('data-theme', t);
    try { localStorage.setItem(THEME_KEY, t); } catch (e) {}
    var btn = document.getElementById('theme-toggle');
    if (btn) btn.textContent = t === 'dark' ? '☀️' : '🌙';
  }
  function toggleTheme() {
    setTheme(document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
  }

  function go(hash) { if (location.hash === hash) route(); else location.hash = hash; }

  function route() {
    if (!App.ctx) return;
    var parts = (location.hash || '#/dash').replace(/^#\//, '').split('/');
    var view = parts[0] || 'dash';
    var arg = parts.slice(1).join('/'); try { arg = decodeURIComponent(arg); } catch (e) {}
    var root = document.getElementById('app');
    if (view === 'fila') App.views.fila(root);
    else if (view === 'bloco') App.views.bloco(root, arg);
    else if (view === 'lista') App.views.blocoList(root, arg);
    else if (view === 'config') App.views.config(root);
    else App.views.dashboard(root);
    window.scrollTo(0, 0);
    highlightNav(view);
  }
  function highlightNav(view) {
    [['dash', view === 'dash' || view === 'lista'], ['fila', view === 'fila']].forEach(function (p) {
      var b = document.getElementById('nav-' + p[0]); if (b) b.classList.toggle('active', p[1]);
    });
  }

  function proximoBloco() {
    var a = App.queue.next(App.ctx.atoms, App.store);
    if (!a) { App.views.toast('Fila vazia — tudo fechado! 🎉'); go('#/dash'); return; }
    go('#/bloco/' + encodeURIComponent(a.id));
  }

  function boot() {
    initTheme();
    document.getElementById('theme-toggle').addEventListener('click', toggleTheme);
    document.getElementById('nav-dash').addEventListener('click', function () { go('#/dash'); });
    document.getElementById('nav-fila').addEventListener('click', function () { go('#/fila'); });
    document.getElementById('nav-config').addEventListener('click', function () { go('#/config'); });
    window.addEventListener('hashchange', route);

    App.data.load().then(function (bundle) {
      App.store.init(bundle.state, bundle.atoms);
      App.ctx = {
        atoms: bundle.atoms, items: bundle.items,
        itemsByBloco: App.data.itemsByBloco(bundle.items),
        blocos: App.data.blocos(bundle.atoms),
        seedState: bundle.state
      };
      route();
    }).catch(function (e) {
      document.getElementById('app').innerHTML =
        '<div class="card error"><h2>Erro ao carregar dados</h2><p>' + String(e.message || e) +
        '</p><p class="muted">Abra via servidor (serve.ps1) ou garanta que <code>data/seed.js</code> exista (rode <code>python data/build_seed.py</code>).</p></div>';
    });
  }

  App.app = { go: go, route: route, proximoBloco: proximoBloco, setTheme: setTheme };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})(window.App = window.App || {});
