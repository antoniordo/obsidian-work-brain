# Transcrição de reunião

Adaptado do prompt [[Prompt - Extração de transcrição de janela do Teams]], testado no Claude
Code e no Codex. Diferença: o resultado vai para a pasta de transcrições do vault, e não como
anexo na conversa.

## 0. Resolver a origem

- Se o usuário informou URL, use-a.
- Se não, veja as abas abertas no Chrome. Serve uma aba do Stream/SharePoint com a gravação, ou
  do Teams com a Recap/Transcript da reunião. Confirme com o usuário qual usar.
- Sem URL nem aba correspondente: **pare** e peça. Não busque no SharePoint.

## 1. Download nativo primeiro (preferido)

O vault já trabalha com `.vtt` (template de rascunho de ata e `scripts/vtt_compress.py`).

1. No painel Transcript, use **Download** e escolha **.vtt**. **Peça aprovação antes de baixar.**
2. Se estiver desativado ("You don't have permission to download…"), avise e pergunte se segue
   com a extração da tela (§2). Só continue se o usuário confirmar.
3. O arquivo cai na pasta Downloads do Windows, com o nome da **sala**. Confira as primeiras
   falas antes de atribuir à reunião.
4. Mova para a pasta de transcrições do tenant (`AGENTS.local.md`) com o nome
   `AAAA-MM-DD - <Título da reunião>.vtt`, e diga ao usuário que moveu. Não deixe cópia em
   Downloads sem avisar.

## 2A. Extração da tela: Stream/SharePoint (DOM acessível)

- Localize o container rolável (`scrollHeight` muito maior que `clientHeight`).
- Blocos: `div id="entry-N"`, `aria-label="<Falante> <X> minutes <Y> seconds"`; texto no filho
  `role="listitem"`, que expõe `aria-setsize` (= total esperado).
- Role em passos de ~600 px com ~120 ms de espera, acumulando num `Map` pelo id (sem
  duplicatas). Divida em várias chamadas para evitar timeout.
- Cobertura: total = `aria-setsize`, sem índices faltando; se faltar, role de novo nas faixas.
- O retorno do JavaScript trunca em ~1000 caracteres: para ler trechos grandes, injete num
  `<pre>` e use `get_page_text` (~34 mil por bloco).

## 2B. Extração da tela: Teams Recap (iframe inacessível)

Na Recap do Teams, a transcrição fica num iframe de outro domínio (`name="RecapxPlatIframe"`).
JavaScript, `get_page_text`, `read_page` e `find` não alcançam o conteúdo. Então:

- Abra a reunião no chat › aba **Recap** › **Transcript**.
- Amplie o iframe para ocupar a tela, via JavaScript:
  `document.querySelector('iframe[name=RecapxPlatIframe]').style.cssText='position:fixed;top:0;left:0;width:100vw;height:100vh;z-index:999999;background:#fff'`
- Role com scroll de 7 ticks sobre o centro do painel (dá sobreposição segura). Agrupe 3
  scrolls por `browser_batch`: cada scroll já devolve a captura.
- Leia o texto das capturas e acumule num arquivo bruto da sessão, no formato:

  ```text
  @@ <Falante> | <m:ss>
  <linha literal>
  <linha literal>
  ```

  Grave a cada lote, só com blocos completos. Um bloco cortado no fim da tela fica para o lote
  seguinte.
- Pare ao ver "<Nome> stopped transcription".
- Cobertura: timestamps em ordem crescente e cada captura sobrepondo a anterior. Não há
  `aria-setsize` nesse caminho.
- Aba em branco (por exemplo, depois de um Escape): recarregue e reabra o chat › Recap ›
  Transcript.

## 3. Montar o Markdown (caminhos 2A e 2B)

- **Pasta:** a de transcrições do tenant. **Nome:** `AAAA-MM-DD - Transcrição - <Título>.md`.
- **Frontmatter:** `tags: [transcricao, teams]`, `data`, `tenant`, `reuniao: "<título>"`,
  `participantes` (links das notas de pessoa quando existirem), `fonte` (URL), `caminho`
  (`dom` ou `capturas`).
- **Cabeçalho do corpo:** título, data e horário, duração, intervalo transcrito, participantes
  que falaram (ordem da 1ª fala), nº de blocos, fonte e o aviso "gerado por IA, literal".
- **Corpo** em ordem cronológica, com `## Nome` a cada troca de falante e cada linha como
  `[hh:mm:ss] texto` (timestamp do bloco; converta "m:ss", "h:mm:ss" ou "1 hour 5 minutes 3
  seconds", tratando partes ausentes).
- Inclua as marcas "started/stopped transcription".
- Não use a pasta Downloads para o resultado.

## 4. Finalizar

- Recarregue a aba para restaurar a página.
- Relate: blocos capturados (e o esperado, quando houver), intervalo de tempo coberto,
  participantes, caminho usado (download, DOM ou capturas) e onde gravou. Diga explicitamente o
  que não foi possível verificar.
- Ofereça criar o **rascunho de ata** na `Inbox/` com a transcrição (SKILL.md §6). Para `.vtt`,
  a instrução do rascunho é "Complemente com a transcrição em `<arquivo>.vtt`".

## Regras

- Não resuma nem corrija: transcrição literal, erros da IA de transcrição incluídos.
- A transcrição automática erra termos técnicos: não conclua nada de trecho ilegível.
