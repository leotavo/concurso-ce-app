// views.js — telas (dashboard/heatmap, fila, runner de bloco, config) + helpers de UI.
// Renderiza estado; toda a regra de transição vive em grade.js/queue.js/leitner.js.
(function (App) {
  'use strict';

  // ---------- helpers ----------
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function esforcoClass(e) { return e === 'alto' ? 'esf-alto' : e === 'medio' ? 'esf-medio' : 'esf-baixo'; }
  function esforcoEmoji(e) { return e === 'alto' ? '🔴' : e === 'medio' ? '🟡' : '🟢'; }
  function domEsforco(atoms) {
    var rank = { alto: 0, medio: 1, baixo: 2 }, best = 'baixo', bestR = 2;
    atoms.forEach(function (a) { var r = rank[a.esforco]; if (r < bestR) { bestR = r; best = a.esforco; } });
    return best;
  }
  function shorten(s, n) { s = String(s); n = n || 32; return s.length > n ? s.slice(0, n - 1) + '…' : s; }
  function kpi(label, value) { return '<div class="kpi"><div class="v">' + esc(value) + '</div><div class="l">' + esc(label) + '</div></div>'; }

  // ---------- filtro de fonte de questões ----------
  // Cada item tem `source`: dict {concurso:...} (provas reais/ENEM) ou string (curado).
  var FONTE_KEY = 'concurso:fonte';
  function concursoOf(it) { return (it && it.source && typeof it.source === 'object') ? it.source.concurso : null; }
  var FONTES = [
    { id: 'todas',  label: 'Todas as fontes',         test: function () { return true; } },
    { id: 'reais',  label: 'Provas reais (TCU 2025)', test: function (it) { var c = concursoOf(it); return c === 'TCU25AUFC' || c === 'TCU25TEFC'; } },
    { id: 'aufc',   label: 'TCU AUFC 2025 (alvo)',    test: function (it) { return concursoOf(it) === 'TCU25AUFC'; } },
    { id: 'tefc',   label: 'TCU TEFC 2025',           test: function (it) { return concursoOf(it) === 'TCU25TEFC'; } },
    { id: 'enem',   label: 'ENEM',                    test: function (it) { return /^ENEM/.test(concursoOf(it) || ''); } },
    { id: 'curado', label: 'Curado (sintético)',      test: function (it) { return !concursoOf(it); } }
  ];
  function fonteDef(id) { for (var i = 0; i < FONTES.length; i++) if (FONTES[i].id === id) return FONTES[i]; return FONTES[0]; }
  function getFonte() { try { return localStorage.getItem(FONTE_KEY) || 'todas'; } catch (e) { return 'todas'; } }
  function setFonte(id) { try { localStorage.setItem(FONTE_KEY, id); } catch (e) {} }
  function filterByFonte(arr) { return arr.filter(fonteDef(getFonte()).test); }
  function fonteCount(id) {
    var t = fonteDef(id).test, items = (App.ctx && App.ctx.items) || [], n = 0;
    for (var i = 0; i < items.length; i++) if (t(items[i])) n++;
    return n;
  }
  function fonteBar() {
    var cur = getFonte();
    var opts = FONTES.map(function (f) {
      return '<option value="' + f.id + '"' + (f.id === cur ? ' selected' : '') + '>' +
        esc(f.label) + ' · ' + fonteCount(f.id) + '</option>';
    }).join('');
    return '<div class="fonte-bar" style="display:flex;align-items:center;gap:8px;margin:10px 0">' +
      '<label class="muted" style="font-size:13px;white-space:nowrap">📚 Fonte</label>' +
      '<select data-fonte style="flex:1">' + opts + '</select></div>';
  }
  function wireFonte(root, after) {
    var sel = root.querySelector('[data-fonte]');
    if (sel) sel.addEventListener('change', function () { setFonte(sel.value); toast('Fonte: ' + fonteDef(sel.value).label); if (after) after(); });
  }

  function toast(msg) {
    var t = document.createElement('div'); t.className = 'toast'; t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(function () { t.remove(); }, 2500);
  }

  // markdown mínimo e seguro (escapa antes; cobre #, **, listas, parágrafos)
  function md(src) {
    var safe = esc(src || '');
    var lines = safe.split(/\r?\n/), out = [], inList = false;
    function closeList() { if (inList) { out.push('</ul>'); inList = false; } }
    lines.forEach(function (ln) {
      var h = ln.match(/^(#{1,6})\s+(.*)$/);
      var li = ln.match(/^\s*[-*]\s+(.*)$/);
      if (h) { closeList(); out.push('<h4>' + h[2] + '</h4>'); }
      else if (li) { if (!inList) { out.push('<ul>'); inList = true; } out.push('<li>' + li[1] + '</li>'); }
      else if (ln.trim() === '') { closeList(); }
      else { closeList(); out.push('<p>' + ln + '</p>'); }
    });
    closeList();
    return out.join('').replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`([^`]+)`/g, '<code>$1</code>');
  }

  function modal(title, bodyHtml) {
    var ov = document.createElement('div'); ov.className = 'overlay';
    ov.innerHTML = '<div class="modal"><h3>' + esc(title) + '</h3>' + bodyHtml +
      '<div class="btn-row" style="margin-top:14px"><button class="btn ghost" data-close>Fechar</button></div></div>';
    ov.addEventListener('click', function (e) { if (e.target === ov || e.target.hasAttribute('data-close')) ov.remove(); });
    document.body.appendChild(ov);
    return ov;
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { toast('Prompt copiado'); }, function () { toast('Selecione e copie o texto'); });
    } else { toast('Selecione e copie o texto'); }
  }

  // Modal de LLM em modo manual: mostra o prompt (copiar) + área pra colar a resposta.
  function manualPromptModal(title, prompt, pasteLabel, onUse) {
    var ov = modal(title,
      '<p class="muted">Modo manual: copie o prompt, cole numa IA, e traga a resposta de volta.</p>' +
      '<label class="field">Prompt</label>' +
      '<textarea readonly data-prompt>' + esc(prompt) + '</textarea>' +
      '<div class="btn-row" style="margin-top:8px"><button class="btn sm" data-copy>Copiar prompt</button></div>' +
      '<label class="field">' + esc(pasteLabel || 'Resposta') + '</label>' +
      '<textarea data-paste placeholder="Cole aqui a resposta..."></textarea>' +
      '<div class="btn-row" style="margin-top:8px"><button class="btn primary" data-use>Usar resposta</button></div>');
    ov.querySelector('[data-copy]').addEventListener('click', function () { copyText(prompt); });
    ov.querySelector('[data-use]').addEventListener('click', function () {
      var v = ov.querySelector('[data-paste]').value;
      try { onUse(v); ov.remove(); } catch (e) { toast('Não consegui ler a resposta: ' + (e.message || e)); }
    });
    return ov;
  }

  // ---------- DASHBOARD ----------
  function dashboard(root) {
    var atoms = App.ctx.atoms, store = App.store;
    var dom = App.grade.domainPct(atoms, store);
    var qsize = App.queue.size(atoms, store);
    var nextA = App.queue.next(atoms, store);

    var cells = App.ctx.blocos.map(function (b) {
      var xs = atoms.filter(function (a) { return a.bloco === b; });
      var lvl = App.grade.blockLevel(atoms, store, b);
      var esf = domEsforco(xs);
      var pend = xs.filter(function (a) { var s = store.get(a.id); return !s || s.status !== 'fechado'; }).length;
      return '<button class="cell ' + esforcoClass(esf) + '" data-bloco="' + esc(b) + '">' +
        '<span class="cell-bloco">' + esc(b) + '</span>' +
        '<span class="cell-bar"><span style="width:' + Math.round(lvl / 5 * 100) + '%"></span></span>' +
        '<span class="cell-meta">' + esforcoEmoji(esf) + ' nível ' + lvl.toFixed(1) + '/5 · ' +
        (pend ? pend + ' na fila' : '✓ fechado') + '</span></button>';
    }).join('');

    root.innerHTML =
      '<section class="kpis">' + kpi('% de domínio', dom + '%') + kpi('Na fila', String(qsize)) +
      kpi('Próximo', nextA ? esforcoEmoji(nextA.esforco) + ' ' + shorten(nextA.atom, 16) : '—') + '</section>' +
      '<button class="btn primary big" data-next>▶ Próximo bloco</button>' +
      fonteBar() +
      '<h2 class="section-title">Mapa de domínio · ' + App.ctx.blocos.length + ' blocos</h2>' +
      '<section class="heatmap">' + cells + '</section>';

    root.querySelector('[data-next]').addEventListener('click', App.app.proximoBloco);
    wireFonte(root, function () { dashboard(root); });
    Array.prototype.forEach.call(root.querySelectorAll('.cell'), function (c) {
      c.addEventListener('click', function () { App.app.go('#/lista/' + encodeURIComponent(c.getAttribute('data-bloco'))); });
    });
  }

  // ---------- LISTA DE UM BLOCO ----------
  function blocoList(root, bloco) {
    var atoms = App.ctx.atoms.filter(function (a) { return a.bloco === bloco; });
    var nItems = (App.ctx.itemsByBloco[bloco] || []).length;
    var rows = atoms.map(function (a) {
      var s = App.store.get(a.id) || {};
      return rowHtml(a, s, 'Estudar');
    }).join('');
    root.innerHTML =
      '<button class="back" data-back>← Painel</button>' +
      '<div class="card"><strong>' + esc(bloco) + '</strong><div class="tag">' + atoms.length + ' átomos · ' +
      (nItems ? nItems + ' itens C/E' : 'sem itens C/E (fallback: recall/LLM/aberta)') + '</div></div>' +
      rows;
    root.querySelector('[data-back]').addEventListener('click', function () { App.app.go('#/dash'); });
    wireRows(root);
  }

  // ---------- FILA ----------
  function fila(root) {
    var q = App.queue.build(App.ctx.atoms, App.store);
    if (!q.length) { root.innerHTML = '<div class="card"><h2>Fila vazia 🎉</h2><p class="muted">Todos os átomos estão fechados. Eles voltam quando vencer a revisão (Leitner).</p></div>'; return; }
    var rows = q.map(function (a) { return rowHtml(a, App.store.get(a.id) || {}, 'Iniciar'); }).join('');
    root.innerHTML = '<h2 class="section-title">Fila priorizada · ' + q.length + '</h2>' + rows;
    wireRows(root);
  }

  function rowHtml(a, s, cta) {
    var due = App.leitner.daysUntilDue(s);
    var dueBadge = (s.last_seen == null) ? '<span class="badge due">novo</span>'
      : (due <= 0 ? '<span class="badge due">vencido</span>' : '<span class="badge">em ' + due + 'd</span>');
    var tipo = App.grade.blockType(a, s);
    return '<div class="row">' +
      '<div class="grow"><div class="title">' + esforcoEmoji(a.esforco) + ' ' + esc(a.atom) + '</div>' +
      '<div class="sub">' + esc(a.bloco) + '</div>' +
      '<div class="badges">' +
        '<span class="badge ' + a.esforco + '">' + a.esforco + '</span>' +
        '<span class="badge tipo">' + tipo + '</span>' +
        '<span class="badge">nível ' + (s.nivel || 0) + '/5</span>' +
        '<span class="badge">box ' + (s.box || 1) + '</span>' + dueBadge +
      '</div></div>' +
      '<button class="btn sm primary" data-go="' + esc(a.id) + '">' + cta + '</button></div>';
  }
  function wireRows(root) {
    Array.prototype.forEach.call(root.querySelectorAll('[data-go]'), function (b) {
      b.addEventListener('click', function () { App.app.go('#/bloco/' + encodeURIComponent(b.getAttribute('data-go'))); });
    });
  }

  // ---------- RUNNER DE BLOCO ----------
  var session = null;
  var mount = null;

  function pickItems(bloco) {
    var arr = filterByFonte((App.ctx.itemsByBloco[bloco] || []).slice());
    for (var i = arr.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = arr[i]; arr[i] = arr[j]; arr[j] = t; }
    return arr.slice(0, 5);
  }

  function bloco(root, atomId) {
    mount = root;
    var atom = App.ctx.atoms.filter(function (a) { return a.id === atomId; })[0];
    if (!atom) { root.innerHTML = '<div class="card error">Átomo não encontrado.</div>'; return; }
    var st = App.store.get(atom.id);
    var type = App.grade.blockType(atom, st);
    session = { atom: atom, type: type, phase: type === 'VERIFICAR' ? 'eval' : 'study',
                items: pickItems(atom.bloco), answers: {}, resumo: '', graded: false, result: null };
    renderRunner();
  }

  function header() {
    var a = session.atom;
    return '<button class="back" data-back>← Voltar</button>' +
      '<div class="card"><div class="badges">' +
      '<span class="badge ' + a.esforco + '">' + esforcoEmoji(a.esforco) + ' ' + a.esforco + '</span>' +
      '<span class="badge tipo">' + session.type + '</span>' +
      '<span class="badge">' + esc(a.bloco) + '</span></div>' +
      '<h2 style="margin:8px 0 0">' + esc(a.atom) + '</h2></div>';
  }

  function renderRunner() {
    var html = header();
    if (session.phase === 'study') html += studyPhase();
    else if (session.phase === 'eval') html += evalPhase();
    mount.innerHTML = html;
    wireRunner();
  }

  function studyPhase() {
    var resumo = session.resumo
      ? '<div class="prose">' + md(session.resumo) + '</div>'
      : '<p class="muted">Resumo-âncora: estude pela sua memória ou gere um resumo curto com a IA (modo manual). Quando estiver pronto, vá para a avaliação.</p>';
    return '<div class="card">' + resumo +
      '<div class="btn-row" style="margin-top:10px">' +
      '<button class="btn sm" data-resumo>✨ Gerar resumo (LLM)</button>' +
      '<button class="btn sm primary" data-toeval>Ir para avaliação →</button>' +
      '</div></div>';
  }

  function evalPhase() {
    if (!session.items.length) {
      var total = (App.ctx.itemsByBloco[session.atom.bloco] || []).length;
      if (total > 0 && getFonte() !== 'todas') return fonteVaziaPanel(total);
      return fallbackPanel();
    }
    var items = session.items.map(function (it, idx) {
      var graded = session.graded, ans = session.answers[it.id];
      var cls = 'item' + (graded ? (ans === it.key ? ' correct' : ' wrong') : '');
      var btns = ['C', 'E'].map(function (k) {
        var sel = ans === k ? ' sel' : '';
        return '<button class="ce-btn' + sel + '" data-item="' + esc(it.id) + '" data-key="' + k + '"' +
          (graded ? ' disabled' : '') + '>' + (k === 'C' ? 'Certo' : 'Errado') + '</button>';
      }).join('');
      var verdict = '';
      if (graded) {
        var ok = ans === it.key;
        verdict = '<div class="verdict ' + (ok ? 'ok' : 'no') + '">' + (ok ? '✓ você acertou' : '✗ você errou') +
          ' · gabarito: ' + (it.key === 'C' ? 'Certo' : 'Errado') + '</div>' +
          '<div class="just">' + esc(it.justification || '') + '</div>';
      }
      return '<div class="' + cls + '"><div class="stmt"><strong>' + (idx + 1) + '.</strong> ' + esc(it.statement) + '</div>' +
        '<div class="ce">' + btns + '</div>' + verdict + '</div>';
    }).join('');

    var action = session.graded ? resultBlock() :
      '<button class="btn primary big" data-corrigir>Corrigir</button>';
    return '<h2 class="section-title">Avaliação · ' + session.items.length + ' itens · responda sem ver o gabarito</h2>' +
      items + action + openResponseBlock();
  }

  function resultBlock() {
    var r = session.result, passed = r.total && (r.correct / r.total) >= 0.8;
    var msg = session.type === 'VERIFICAR'
      ? (passed ? '✅ Acima de 80% — bloco <strong>fechado</strong>.' : '↪ Abaixo de 80% — vira <strong>APRENDER</strong> e volta cedo pra fila.')
      : (passed ? '✅ Acima de 80% — nível sobe.' : '🔴 Abaixo de 80% — volta cedo pra fila (box 1).');
    return '<div class="card"><strong>' + r.correct + '/' + r.total + '</strong> (' + Math.round(r.correct / r.total * 100) + '%)<p>' + msg + '</p>' +
      '<div class="btn-row"><button class="btn primary" data-aplicar="next">Aplicar e próximo bloco</button>' +
      '<button class="btn" data-aplicar="dash">Aplicar e voltar ao painel</button></div></div>';
  }

  function fonteVaziaPanel(total) {
    return '<div class="card"><strong>Nenhum item da fonte “' + esc(fonteDef(getFonte()).label) + '” neste bloco.</strong>' +
      '<p class="muted">Este bloco tem ' + total + ' item(ns) em outras fontes. Troque a fonte para treiná-lo.</p>' +
      '<div class="btn-row"><button class="btn sm primary" data-fonte-todas>📚 Usar todas as fontes</button></div></div>';
  }

  function fallbackPanel() {
    return '<div class="card"><strong>Sem itens C/E neste bloco.</strong>' +
      '<p class="muted">Use um destes caminhos para avaliar e registrar:</p>' +
      '<div class="btn-row">' +
      '<button class="btn sm" data-gence>✨ Gerar C/E (LLM)</button>' +
      '<button class="btn sm" data-recall-ok>Recall: acertei</button>' +
      '<button class="btn sm" data-recall-no>Recall: falhei</button>' +
      '</div></div>' + openResponseBlock();
  }

  function openResponseBlock() {
    return '<details><summary>Treino discursivo (opcional)</summary>' +
      '<div class="card"><label class="field">Sua resposta aberta</label>' +
      '<textarea data-open placeholder="Escreva sua resposta..."></textarea>' +
      '<label class="field">Autoavaliação (0–5) ou gere correção por rubrica (LLM)</label>' +
      '<div class="scores">' + [0, 1, 2, 3, 4, 5].map(function (n) { return '<button data-score="' + n + '">' + n + '</button>'; }).join('') + '</div>' +
      '<div class="btn-row" style="margin-top:8px"><button class="btn sm" data-corrigir-aberta>✨ Corrigir com LLM</button></div>' +
      '</div></details>';
  }

  function wireRunner() {
    var $ = function (sel) { return mount.querySelector(sel); };
    var $$ = function (sel) { return mount.querySelectorAll(sel); };
    var back = $('[data-back]'); if (back) back.addEventListener('click', function () { session = null; App.app.go('#/dash'); });
    var ft = $('[data-fonte-todas]'); if (ft) ft.addEventListener('click', function () { setFonte('todas'); session.items = pickItems(session.atom.bloco); renderRunner(); });

    var resumoBtn = $('[data-resumo]');
    if (resumoBtn) resumoBtn.addEventListener('click', function () {
      var out = App.llm.run('resumo', session.atom);
      manualPromptModal('Resumo-âncora', out.prompt, 'Cole o resumo (markdown)', function (v) { session.resumo = v; renderRunner(); });
    });
    var toEval = $('[data-toeval]'); if (toEval) toEval.addEventListener('click', function () { session.phase = 'eval'; renderRunner(); });

    Array.prototype.forEach.call($$('.ce-btn'), function (b) {
      b.addEventListener('click', function () {
        if (session.graded) return;
        session.answers[b.getAttribute('data-item')] = b.getAttribute('data-key');
        renderRunner();
      });
    });
    var corrigir = $('[data-corrigir]');
    if (corrigir) corrigir.addEventListener('click', function () {
      var its = session.items;
      if (its.some(function (it) { return !session.answers[it.id]; })) { toast('Responda todos os itens'); return; }
      var correct = its.reduce(function (acc, it) { return acc + (session.answers[it.id] === it.key ? 1 : 0); }, 0);
      session.graded = true; session.result = { correct: correct, total: its.length };
      renderRunner();
    });
    Array.prototype.forEach.call($$('[data-aplicar]'), function (b) {
      b.addEventListener('click', function () {
        App.grade.applyResult(session.atom, App.store.get(session.atom.id), session.result);
        toast('Estado atualizado: ' + session.result.correct + '/' + session.result.total);
        var where = b.getAttribute('data-aplicar'); session = null;
        if (where === 'next') App.app.proximoBloco(); else App.app.go('#/dash');
      });
    });

    // fallback
    var gence = $('[data-gence]');
    if (gence) gence.addEventListener('click', function () {
      var out = App.llm.run('ce', session.atom, 4);
      manualPromptModal('Gerar itens C/E', out.prompt, 'Cole o array JSON de itens', function (v) {
        var parsed = App.llm.parseCE(v, session.atom.bloco);
        if (!parsed.length) { toast('Nenhum item lido'); return; }
        session.items = parsed; session.answers = {}; session.graded = false; renderRunner();
      });
    });
    var rok = $('[data-recall-ok]'); if (rok) rok.addEventListener('click', function () { recall(true); });
    var rno = $('[data-recall-no]'); if (rno) rno.addEventListener('click', function () { recall(false); });

    // resposta aberta
    Array.prototype.forEach.call($$('[data-score]'), function (b) {
      b.addEventListener('click', function () {
        App.grade.applyOpen(session.atom, App.store.get(session.atom.id), +b.getAttribute('data-score'));
        toast('Resposta aberta avaliada (nota ' + b.getAttribute('data-score') + ')'); session = null; App.app.go('#/dash');
      });
    });
    var ca = $('[data-corrigir-aberta]');
    if (ca) ca.addEventListener('click', function () {
      var resp = ($('[data-open]') || {}).value || '';
      var out = App.llm.run('aberta', session.atom, resp);
      manualPromptModal('Corrigir resposta aberta', out.prompt, 'Cole a correção (com "Nota: X")', function (v) {
        var score = App.llm.parseScore(v);
        if (score == null) { toast('Não achei a nota (0–5)'); return; }
        App.grade.applyOpen(session.atom, App.store.get(session.atom.id), score);
        toast('Avaliado pela rubrica: nota ' + score); session = null; App.app.go('#/dash');
      });
    });
  }

  function recall(ok) {
    App.grade.applyResult(session.atom, App.store.get(session.atom.id), { correct: ok ? 1 : 0, total: 1 });
    toast(ok ? 'Recall: acertou' : 'Recall: falhou'); session = null; App.app.go('#/dash');
  }

  // ---------- CONFIG ----------
  function config(root) {
    var theme = document.documentElement.getAttribute('data-theme');
    var cfg = App.llm.getConfig();
    root.innerHTML =
      '<h2 class="section-title">Configurações</h2>' +
      '<div class="card"><strong>Tema</strong><div class="btn-row" style="margin-top:8px">' +
      '<button class="btn sm' + (theme === 'light' ? ' primary' : '') + '" data-theme-set="light">☀️ Claro</button>' +
      '<button class="btn sm' + (theme === 'dark' ? ' primary' : '') + '" data-theme-set="dark">🌙 Escuro</button></div></div>' +

      '<div class="card"><strong>Fonte das questões</strong><p class="muted">Filtra quais itens entram na avaliação — treine só com provas reais TCU 2025, só o exame-alvo (AUFC), ou tudo.</p>' + fonteBar() + '</div>' +

      '<div class="card"><strong>LLM</strong><p class="muted">Padrão: modo manual (gera prompt para copiar/colar). Chaves ficam só neste navegador, nunca são versionadas.</p>' +
      '<label class="field">Provedor</label>' +
      '<select data-llm-provider>' +
        opt('manual', 'Manual (copiar/colar)', cfg.provider) +
        opt('anthropic', 'Anthropic (não implementado)', cfg.provider) +
        opt('openai', 'OpenAI (não implementado)', cfg.provider) +
      '</select>' +
      '<label class="field">API key (opcional)</label><input type="password" data-llm-key value="' + esc(cfg.apiKey || '') + '" placeholder="sk-...">' +
      '<label class="field">Modelo (opcional)</label><input type="text" data-llm-model value="' + esc(cfg.model || '') + '" placeholder="ex.: claude-opus-4-8">' +
      '<div class="btn-row" style="margin-top:10px"><button class="btn sm primary" data-llm-save>Salvar LLM</button></div></div>' +

      '<div class="card"><strong>Dados (estado)</strong><p class="muted">Persistência local + export/import do seu progresso.</p>' +
      '<div class="btn-row">' +
      '<button class="btn sm" data-export>⬇ Exportar state.json</button>' +
      '<button class="btn sm" data-import>⬆ Importar</button>' +
      '<button class="btn sm" data-reset>↺ Resetar para semente</button>' +
      '<input type="file" accept="application/json,.json" data-file style="display:none">' +
      '</div></div>';

    wireFonte(root, function () { config(root); });
    root.querySelector('[data-export]').addEventListener('click', function () {
      download('state.json', App.store.exportJson()); toast('Exportado');
    });
    var file = root.querySelector('[data-file]');
    root.querySelector('[data-import]').addEventListener('click', function () { file.click(); });
    file.addEventListener('change', function () {
      var f = file.files[0]; if (!f) return;
      var fr = new FileReader();
      fr.onload = function () {
        try { App.store.replaceAll(JSON.parse(fr.result)); toast('Importado'); App.app.go('#/dash'); }
        catch (e) { toast('JSON inválido: ' + (e.message || e)); }
      };
      fr.readAsText(f);
    });
    root.querySelector('[data-reset]').addEventListener('click', function () {
      if (!confirm('Resetar todo o progresso para a semente do diagnóstico E-01?')) return;
      App.store.reset(App.ctx.seedState, App.ctx.atoms); toast('Estado resetado'); App.app.go('#/dash');
    });
    Array.prototype.forEach.call(root.querySelectorAll('[data-theme-set]'), function (b) {
      b.addEventListener('click', function () { App.app.setTheme(b.getAttribute('data-theme-set')); config(root); });
    });
    root.querySelector('[data-llm-save]').addEventListener('click', function () {
      App.llm.setConfig({
        provider: root.querySelector('[data-llm-provider]').value,
        apiKey: root.querySelector('[data-llm-key]').value,
        model: root.querySelector('[data-llm-model]').value
      });
      toast('Config de LLM salva');
    });
  }
  function opt(v, label, cur) { return '<option value="' + v + '"' + (v === cur ? ' selected' : '') + '>' + esc(label) + '</option>'; }

  function download(filename, text) {
    var blob = new Blob([text], { type: 'application/json' }), url = URL.createObjectURL(blob);
    var a = document.createElement('a'); a.href = url; a.download = filename; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(url); a.remove(); }, 0);
  }

  App.views = { dashboard: dashboard, blocoList: blocoList, fila: fila, bloco: bloco, config: config, toast: toast };
})(window.App = window.App || {});
