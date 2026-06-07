// llm.js — camada de LLM PLUGÁVEL e desacoplada. Default = modo manual (gera o prompt p/ copiar e
// colar a resposta de volta). Provedor (Anthropic/OpenAI) fica como ponto de extensão documentado.
(function (App) {
  'use strict';

  var CFG_KEY = 'concurso:llm:v1';

  function getConfig() {
    try { var raw = localStorage.getItem(CFG_KEY); if (raw) return JSON.parse(raw); } catch (e) {}
    return { provider: 'manual', apiKey: '', model: '' };
  }
  function setConfig(cfg) { try { localStorage.setItem(CFG_KEY, JSON.stringify(cfg)); } catch (e) {} return cfg; }

  function promptResumoAncora(atom) {
    return [
      'Você é um tutor de concurso público. Gere um RESUMO-ÂNCORA enxuto (markdown, ~150 palavras)',
      'do assunto abaixo, focado no que cai em prova estilo Cebraspe: definições precisas, pegadinhas',
      'clássicas e diferenças que costumam confundir. Sem introdução, sem enrolação.',
      '',
      'BLOCO: ' + atom.bloco,
      'ASSUNTO: ' + atom.atom
    ].join('\n');
  }

  function promptGerarCE(atom, n) {
    n = n || 4;
    return [
      'Gere ' + n + ' itens CERTO/ERRADO (estilo Cebraspe) ancorados no assunto abaixo.',
      'Misture itens certos e errados; os errados devem trazer pegadinhas plausíveis.',
      'Responda APENAS com um array JSON, cada item no formato:',
      '{ "statement": "...", "key": "C" ou "E", "subtopic": "...", "justification": "..." }',
      'Não revele o gabarito dentro do enunciado.',
      '',
      'BLOCO: ' + atom.bloco,
      'ASSUNTO: ' + atom.atom
    ].join('\n');
  }

  function promptCorrigirAberta(atom, resposta) {
    return [
      'Corrija a resposta discursiva abaixo por uma rubrica 0–5 (0 = nada; 5 = domínio pleno).',
      'Responda em markdown: a primeira linha exatamente como "Nota: X"; depois 2–4 bullets de',
      'lacunas/erros e 1 bullet do que ficou bom.',
      '',
      'ASSUNTO: ' + atom.bloco + ' — ' + atom.atom,
      '',
      'RESPOSTA DO CANDIDATO:',
      resposta || '(vazia)'
    ].join('\n');
  }

  // Em modo manual, devolve o prompt para copiar. Provedores reais são ponto de extensão (não nesta versão).
  function run(kind, atom, extra) {
    var prompt = kind === 'resumo' ? promptResumoAncora(atom)
               : kind === 'ce' ? promptGerarCE(atom, extra)
               : kind === 'aberta' ? promptCorrigirAberta(atom, extra)
               : '';
    var cfg = getConfig();
    if (cfg.provider === 'manual' || !cfg.apiKey) return { manual: true, prompt: prompt };
    throw new Error('Provedor "' + cfg.provider + '" ainda não implementado nesta versão — use o modo manual.');
  }

  // Extrai um array JSON de itens C/E que o usuário colou (tolerante a texto ao redor).
  function parseCE(text, bloco) {
    if (!text) return [];
    var m = text.match(/\[[\s\S]*\]/);
    var arr = JSON.parse(m ? m[0] : text);
    return arr.map(function (it, i) {
      return {
        id: 'llm-' + Date.now() + '-' + i,
        bloco: bloco,
        statement: it.statement,
        key: it.key === 'C' ? 'C' : 'E',
        subtopic: it.subtopic || 'gerado',
        justification: it.justification || ''
      };
    });
  }

  // Lê "Nota: X" de uma correção colada.
  function parseScore(text) {
    if (!text) return null;
    var m = text.match(/nota\s*[:=]?\s*([0-5])/i);
    return m ? +m[1] : null;
  }

  App.llm = {
    getConfig: getConfig, setConfig: setConfig, run: run, parseCE: parseCE, parseScore: parseScore,
    promptResumoAncora: promptResumoAncora, promptGerarCE: promptGerarCE, promptCorrigirAberta: promptCorrigirAberta
  };
})(window.App = window.App || {});
