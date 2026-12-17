(() => {
  /*
   * teams_chat.js — leitura de chats do Microsoft Teams web, para a skill teams-assist.
   *
   * COMO USAR
   *   Passe o arquivo inteiro, sem alteração, na ferramenta de executar JavaScript na aba do
   *   Teams (Claude in Chrome: javascript_tool; no Codex, a equivalente do plugin do Chrome).
   *   É uma expressão síncrona: instala `window.__teams` e devolve uma linha de confirmação.
   *   Some quando a página recarrega — reinstale.
   *
   * FUNÇÕES (todas devolvem texto curto, abaixo do limite de ~1000 caracteres do retorno)
   *   __teams.listar()               conversas da barra lateral, na ordem do Teams
   *   __teams.ler({de, ate, limite}) inicia a leitura do chat ABERTO em segundo plano
   *                                  de/ate: 'AAAA-MM-DD', 'hoje' ou 'ontem' (ate padrão: hoje)
   *                                  limite: máximo de passos de rolagem (padrão 400)
   *   __teams.status()               andamento e resultado da leitura
   *   __teams.cancelar()             interrompe a leitura em andamento
   *   __teams.exibir(bloco)          mostra o Markdown da leitura num <pre> por cima da página,
   *                                  em blocos de ~30 mil caracteres, para ler com get_page_text
   *   __teams.fechar()               remove o <pre>
   *
   * POR QUE ROLAR E ACUMULAR
   *   A lista de mensagens do Teams é virtualizada: só as mensagens perto da área visível existem
   *   no DOM. Ler a tela sem rolar devolve um subconjunto que parece completo. A leitura sobe a
   *   lista aos poucos e guarda cada mensagem pelo id até passar do início do período.
   *
   * DATAS
   *   Fonte preferida: atributo `datetime` do <time> de cada mensagem (data e hora absolutas).
   *   Sem ele, só "HH:MM" (hoje) e "Ontem/Yesterday HH:MM" são reconhecidos pelo texto; mensagens
   *   mais antigas ficam sem data e são contadas em `semData`. Validar no primeiro uso.
   *
   * SÓ LÊ. Não clica, não envia, não reage, não altera nada no Teams.
   * Seletores de mensagem herdados do pacote extracao-teams (validados em nov/2026).
   */
  const SEL = {
    item: '[data-tid="chat-pane-item"]',
    msg: '[data-tid="chat-pane-message"]',
    autor: '[data-tid="message-author-name"]',
    lista: '[data-tid="message-pane-list-viewport"]',
    titulo: '[data-tid="chat-title"]',
  };
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const pad = n => String(n).padStart(2, '0');
  const diaLocal = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  const horaLocal = d => `${pad(d.getHours())}:${pad(d.getMinutes())}`;
  const deslocar = dias => { const d = new Date(); d.setDate(d.getDate() + dias); return diaLocal(d); };
  const reHora = /^\d{1,2}:\d{2}(\s*[AP]M)?$/i;
  const reOntem = /^(ontem|yesterday)\s*/i;
  const reData = /^\d{4}-\d{2}-\d{2}$/;
  const reQuandoCitacao = /^\d{1,2}\/\d{1,2}\/\d{4},?\s+\d{1,2}:\d{2}(\s*[AP]M)?$/i;

  const para24h = h => {
    const m = /^(\d{1,2}):(\d{2})\s*([AP]M)?$/i.exec((h || '').trim());
    if (!m) return null;
    let hh = Number(m[1]);
    const suf = (m[3] || '').toUpperCase();
    if (suf === 'PM' && hh !== 12) hh += 12;
    if (suf === 'AM' && hh === 12) hh = 0;
    return `${pad(hh)}:${m[2]}`;
  };

  const quando = node => {
    const t = node.querySelector('time');
    if (!t) return null;
    const iso = t.getAttribute('datetime');
    const d = iso ? new Date(iso) : null;
    if (d && !isNaN(d)) return { data: diaLocal(d), hora: horaLocal(d), ts: d.getTime(), fonte: 'datetime' };
    const txt = (t.textContent || '').trim();
    if (reHora.test(txt)) return { data: deslocar(0), hora: para24h(txt), ts: null, fonte: 'texto' };
    if (reOntem.test(txt)) return { data: deslocar(-1), hora: para24h(txt.replace(reOntem, '')), ts: null, fonte: 'texto' };
    return { data: null, hora: null, ts: null, fonte: 'indeterminada', bruto: txt.slice(0, 40) };
  };

  const resolverDia = v => (v === 'hoje' || !v) ? deslocar(0) : v === 'ontem' ? deslocar(-1) : v;

  const T = (window.__teams = window.__teams || {});
  T.versao = '2026-12-01';

  T.listar = () => {
    const itens = [...document.querySelectorAll('[role="treeitem"][aria-level="2"]')];
    const nomes = itens.map(i => (i.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 50));
    const temMais = nomes.some(n => /see more|ver mais/i.test(n));
    return JSON.stringify({ total: itens.length, temMais, nomes });
  };

  function coletar(job) {
    let ultimoAutor = null;
    document.querySelectorAll(SEL.item).forEach(node => {
      const m = node.querySelector(SEL.msg);
      if (!m) return;                                     // separador de dia, aviso de sistema
      const q = quando(node);
      if (!q) return;
      const autorVisivel = node.querySelector(SEL.autor)?.textContent?.trim() || null;
      const autor = autorVisivel || ultimoAutor;
      if (autorVisivel) ultimoAutor = autorVisivel;
      if (!q.data) {
        job.semData++;
        job.exemploSemData = q.bruto;
        if (job.de >= deslocar(-1)) job.alcancouInicio = true;  // hoje/ontem sempre têm data legível
        return;
      }
      if (q.data < job.de) { job.alcancouInicio = true; return; }
      if (q.data > job.ate) return;
      const corpo = m.querySelector('[id^="content-"]') || m;
      const texto = (corpo.innerText || '').trim();
      const id = corpo.id || `${q.data} ${q.hora} ${texto.slice(0, 60)}`;
      const existente = job.msgs.get(id);
      if (existente) {
        if (!existente.autor && autor) { existente.autor = autor; existente.autorInferido = !autorVisivel; }
        return;
      }
      const resto = (node.textContent || '').replace(corpo.textContent || '', '');
      job.msgs.set(id, {
        autor, autorInferido: !autorVisivel && !!autor,
        data: q.data, hora: q.hora, ts: q.ts,
        texto: texto.slice(0, 8000),
        // o texto visível dos links vem truncado com "…"; o href é completo
        links: [...new Set([...corpo.querySelectorAll('a[href]')].map(a => a.href)
          .filter(h => !h.includes('/l/message')))],
        imagens: [...corpo.querySelectorAll('img')].filter(i =>
          !/profilepicture/i.test(i.src) && !i.src.startsWith('data:') && i.naturalWidth > 40).length,
        editada: /\b(Edited|Editado)\b/.test(resto),
        ord: Number((corpo.id || '').replace(/\D/g, '')) || 0,
      });
    });
  }

  async function executar(job, limite) {
    for (let i = 0; i < 20 && !document.querySelector(SEL.lista); i++) await espera(500);
    const lista = document.querySelector(SEL.lista);
    if (!lista) { job.estado = 'erro'; job.erro = 'painel de mensagens não encontrado'; return; }
    lista.scrollTop = lista.scrollHeight;
    await espera(1500);
    let noTopo = 0;
    while (job.passos < limite) {
      if (job.cancelar) { job.estado = 'cancelada'; return; }
      const tituloAgora = document.querySelector(SEL.titulo)?.textContent?.trim() || null;
      if (tituloAgora !== job.titulo) {
        job.estado = 'erro';
        job.erro = `a conversa aberta mudou durante a leitura (agora: ${tituloAgora})`;
        return;
      }
      coletar(job);
      if (job.alcancouInicio) break;
      if (lista.scrollTop === 0) {
        if (++noTopo > 4) { job.historicoEsgotado = true; break; }   // não carregou mais nada
      } else noTopo = 0;
      lista.scrollTop = Math.max(0, lista.scrollTop - 400);
      job.passos++;
      await espera(600);
    }
    job.estado = 'concluida';
    job.completa = job.alcancouInicio || job.historicoEsgotado;
    job.duracaoS = Math.round((Date.now() - job.inicio) / 1000);
  }

  T.ler = (opcoes = {}) => {
    const de = resolverDia(opcoes.de);
    const ate = resolverDia(opcoes.ate);
    if (!reData.test(de) || !reData.test(ate)) return "erro: de/ate devem ser 'AAAA-MM-DD', 'hoje' ou 'ontem'";
    if (de > ate) return 'erro: de é posterior a ate';
    if (T.job && T.job.estado === 'rodando') return 'erro: já há uma leitura em andamento — __teams.status() ou __teams.cancelar()';
    const titulo = document.querySelector(SEL.titulo)?.textContent?.trim() || null;
    T.job = {
      estado: 'rodando', titulo, de, ate, inicio: Date.now(), passos: 0, semData: 0,
      alcancouInicio: false, historicoEsgotado: false, completa: false, msgs: new Map(),
    };
    executar(T.job, Number(opcoes.limite) || 400)
      .catch(e => { T.job.estado = 'erro'; T.job.erro = String(e).slice(0, 200); });
    return `leitura iniciada: "${titulo}" de ${de} a ${ate}. Acompanhe com __teams.status()`;
  };

  T.cancelar = () => { if (T.job) T.job.cancelar = true; return 'cancelamento pedido'; };

  T.status = () => {
    const j = T.job;
    if (!j) return 'nenhuma leitura iniciada';
    const msgs = [...j.msgs.values()];
    return JSON.stringify({
      estado: j.estado, titulo: j.titulo, de: j.de, ate: j.ate, total: msgs.length,
      passos: j.passos, completa: j.completa, alcancouInicio: j.alcancouInicio,
      historicoEsgotado: j.historicoEsgotado, semData: j.semData, exemploSemData: j.exemploSemData,
      semAutor: msgs.filter(m => !m.autor).length, duracaoS: j.duracaoS, erro: j.erro,
    });
  };

  const separarCitacao = texto => {
    const l = texto.split('\n');
    if (l.length < 3 || !reQuandoCitacao.test(l[1].trim())) return [null, texto];
    const corpo = [], resto = [];
    let vazia = false;
    for (const linha of l.slice(2)) {
      if (!vazia && !linha.trim()) { vazia = true; continue; }
      (vazia ? resto : corpo).push(linha);
    }
    const citado = corpo.map(x => x.trim()).filter(Boolean).join(' ');
    if (!citado) return [null, texto];
    return [`> *Citação — ${l[0].trim()}, ${l[1].trim()}:*\n> ${citado}`, resto.join('\n').trim()];
  };

  T.markdown = () => {
    const j = T.job;
    if (!j) return '';
    const msgs = [...j.msgs.values()].sort((a, b) =>
      (a.ts && b.ts) ? a.ts - b.ts : a.data !== b.data ? (a.data < b.data ? -1 : 1) : a.ord - b.ord);
    const out = [];
    let diaAtual = null;
    for (const m of msgs) {
      if (m.data !== diaAtual) {
        diaAtual = m.data;
        const [a, mes, d] = m.data.split('-');
        out.push(`## ${d}/${mes}/${a}`, '');
      }
      const marcas = [];
      if (m.editada) marcas.push('editada');
      if (m.imagens) marcas.push(m.imagens === 1 ? 'imagem não baixada' : `${m.imagens} imagens não baixadas`);
      const sufixo = marcas.length ? ` *(${marcas.join(', ')})*` : '';
      out.push(`**${m.autor || '(autor não identificado)'} — ${m.hora || '??:??'}**${sufixo}`, '');
      let [citacao, texto] = separarCitacao(m.texto);
      if (citacao) out.push(citacao, '');
      if (texto) out.push(texto, '');
      for (const h of m.links) if (!texto.includes(h)) out.push(`<${h}>`, '');
    }
    return out.join('\n');
  };

  T.exibir = (bloco = 0) => {
    const md = T.markdown();
    const TAM = 30000;
    const total = Math.max(1, Math.ceil(md.length / TAM));
    if (bloco < 0 || bloco >= total) return `erro: bloco deve estar entre 0 e ${total - 1}`;
    let pre = document.getElementById('teams-assist-saida');
    if (!pre) {
      pre = document.createElement('pre');
      pre.id = 'teams-assist-saida';
      pre.style.cssText = 'position:fixed;inset:0;z-index:2147483647;margin:0;padding:16px;overflow:auto;'
        + 'background:#fff;color:#000;white-space:pre-wrap;font:13px monospace';
      document.body.appendChild(pre);
    }
    pre.textContent = md.slice(bloco * TAM, (bloco + 1) * TAM);
    return `exibindo bloco ${bloco + 1} de ${total} (${md.length} caracteres no total). Leia com get_page_text e depois __teams.fechar()`;
  };

  T.fechar = () => { document.getElementById('teams-assist-saida')?.remove(); return 'saída removida'; };

  return `teams-assist ${T.versao} instalado: __teams.listar(), ler({de, ate}), status(), cancelar(), exibir(bloco), fechar()`;
})()
