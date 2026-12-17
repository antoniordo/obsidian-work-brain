# Ler e buscar no Teams

Operações de consulta: não precisam de aprovação (SKILL.md §3).

> **Estado da validação.** A leitura de chat por rolagem herda seletores do pacote
> `extracao-teams`, validados em nov/2026. A leitura por data (`datetime` do `<time>`), a busca,
> a agenda e as publicações de canal **ainda não foram validadas** neste vault: no primeiro uso,
> confira o resultado na tela e registre aqui o que mudou.

## 1. Preparar a aba

1. Veja as abas abertas. Havendo aba do Teams (`teams.microsoft.com` ou
   `teams.cloud.microsoft`), use-a; se não, abra uma aba nova no endereço do tenant
   (`AGENTS.local.md`).
2. Confira o tenant ativo (SKILL.md §2).
3. Tela de login ou "escolha uma conta": **pare** e peça ao usuário que entre. Não digite nada.
4. Página em branco (`about:blank`) ou travada: recarregue e reinstale o script.

## 2. Listar e abrir conversas

Instale o script: leia `.claude/skills/teams-assist/scripts/teams_chat.js` e passe o **conteúdo inteiro, sem alteração**,
para a ferramenta de JavaScript. Ela devolve `teams-assist … instalado`.

- `__teams.listar()` — conversas da barra lateral, por atividade recente. Os primeiros itens
  (menções, rascunhos, fixadas) ficam sempre no topo: não conclua nada pela posição. Com
  `temMais: true`, clique em **Ver mais / See more** e liste de novo.
- **Abrir:** clique no item pela ferramenta de clique (use `find` para achar o item pelo nome).
  Conversa fora da lista: use a busca (§4) ou o atalho de chat novo só para **localizar**
  (fechar sem enviar nada).

## 3. Ler um chat por período

Com o chat aberto:

```js
__teams.ler({ de: '2026-11-20', ate: 'hoje' })   // de/ate: 'AAAA-MM-DD', 'hoje' ou 'ontem'
__teams.status()                                   // repetir até estado != 'rodando'
```

A leitura roda em segundo plano na página (≈0,6 s por passo de rolagem; mais lento com a aba
em segundo plano). Consulte o `status()` a cada 10–20 s. Sem período informado pelo usuário,
leia o dia de hoje e diga isso.

Confira no `status()` final:

| Campo | Significado |
|---|---|
| `completa: true` | passou do início do período (`alcancouInicio`) ou o histórico acabou (`historicoEsgotado`) |
| `completa: false` | parou no limite de rolagens: avise que pode estar incompleta, ou rode de novo com `limite` maior |
| `semData > 0` | mensagens sem data legível (o Teams não expôs `datetime`); para períodos além de ontem, avise que a leitura por data não é confiável e mostre `exemploSemData` |
| `semAutor > 0` | mensagens sem autor identificado |
| `erro` | `painel de mensagens não encontrado` = chat de reunião ou conversa que não carregou; `a conversa aberta mudou` = alguém trocou de chat na aba |

Para ler o conteúdo:

```js
__teams.exibir(0)    // bloco 1; o retorno diz quantos blocos há
```

Leia com `get_page_text`, repita para os blocos seguintes e termine com `__teams.fechar()`.

O Markdown vem agrupado por dia (`## DD/MM/AAAA`), com `**Autor — HH:MM**`, citações
destacadas e links completos (o texto visível dos links vem truncado com "…"; o script usa o
`href`).

### Vários chats (ex.: "o que conversei hoje")

Percorra a lista de cima para baixo, lendo cada chat no período. Depois de várias conversas
seguidas sem mensagem, confira mais três e pare. Feche a cobertura pela aba **Atividade /
Activity**: toda atividade do período deve pertencer a uma conversa lida. Relate três listas:
lidas (com nº de mensagens), verificadas sem mensagem, não verificadas (com motivo).

## 4. Buscar

Use a caixa de **busca** no topo do Teams (clique nela; digitar ali é consulta, não envio).

1. Digite os termos e confirme com Enter **na caixa de busca**. Confira antes, pela tela, que o
   foco está na busca e não na caixa de mensagem de um chat.
2. Leia os resultados com `get_page_text`/`read_page`. Os filtros (Mensagens, Pessoas,
   Arquivos, Chats e canais…) aparecem como abas ou botões: use-os para restringir.
3. Para o contexto de um resultado, abra-o (o Teams leva ao chat na mensagem) e leia em volta,
   ou use `__teams.ler` com o dia da mensagem.
4. Relate com data, autor, chat e trecho literal. Diga se a busca pode ter ficado curta (o
   Teams mostra os resultados mais relevantes, não todos).

Exemplo: "quando alinhei a reunião com Fulano" → buscar pelo nome e por termos como
"reunião", "agenda", "amanhã"; abrir os resultados do chat com a pessoa; responder com a data e
a mensagem literal.

## 5. Agenda e publicações

**Agenda (consulta).** Abra o app **Calendário** na barra lateral do Teams, escolha a visão
(dia, semana) e navegue até o período. Leia os eventos com `read_page`/`get_page_text`: título,
horário, organizador e local costumam estar no rótulo acessível de cada evento. Para detalhes,
abra o evento e **feche sem alterar nada** (não clique em Aceitar/Recusar). O Outlook web do
mesmo tenant mostra a mesma agenda e pode ser mais legível: use se o Calendário do Teams falhar.

**Publicações de canal.** Ficam em *Equipes e canais / Teams and channels*, fora dos chats.
Leia só quando o usuário pedir: abra o canal e leia com `get_page_text`, rolando para cima e
acumulando. O `teams_chat.js` foi feito para chats e pode não funcionar em canais: confira
`status()`; se der `painel de mensagens não encontrado`, leia pelo texto da página.

## 6. Gravar no vault

Só grave quando o usuário pedir a transcrição ou o registro. Para consultas pontuais, responda
no chat.

- **Pasta:** a de transcrições do tenant (`AGENTS.local.md`); crie se não existir.
- **Nome:** `AAAA-MM-DD - Chat - <conversa>.md`, com a data final do período. Remova da
  conversa os caracteres inválidos em nome de arquivo (`\ / : * ? " < > |`).
- **Frontmatter** (gravar direto no disco, UTF-8/LF, regra 6 do `AGENTS.md`):

```yaml
---
tags:
  - transcricao
  - teams
data: 2026-11-26
periodo_inicio: 2026-11-20
periodo_fim: 2026-11-26
tenant: <id do tenant>
conversa: "<título da conversa>"
participantes: ["[[Fulano de Tal]]", "Beltrano Sem Nota"]
completa: true
---
```

- **Corpo:** `# <conversa>`, uma linha com período, data da extração e "transcrição literal,
  sem resumo", e depois o Markdown de `__teams.exibir`, com os autores trocados pelos links das
  notas de pessoa (SKILL.md §6).
- Se `completa: false` ou `semData > 0`, registre o aviso no topo do corpo.
- Mascare segredos antes de gravar (SKILL.md §6).
