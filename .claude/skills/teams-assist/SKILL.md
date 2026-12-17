---
name: teams-assist
description: 'Use esta skill sempre que o usuário quiser interagir com o Microsoft Teams pelo navegador: ler ou extrair conversas de chat, buscar mensagens, chats, pessoas ou publicações, consultar a agenda, enviar mensagem, iniciar chat com alguém, criar evento/reunião, ou baixar/extrair a transcrição de uma reunião. Acione também quando disser "no Teams", "manda mensagem para", "fala com Fulano", "quando combinei com", "o que tenho na agenda", "marca uma reunião", "pega a transcrição", ou quando um TODO pedir contato com alguém. Funciona com qualquer tenant configurado no AGENTS.local.md e com Claude Code ou Codex, pelo plugin de Chrome de cada um.'
---

# Teams Assist

Skill para o agente operar o Teams web no **Chrome do usuário**, já autenticado, e integrar o
resultado ao vault. Serve para o trabalho braçal: ler e buscar no Teams, e executar envios e
agendamentos que o usuário elaborou aqui.

> **Agnóstica de agente.** Os nomes de ferramenta abaixo são os do **Claude in Chrome**. No
> Codex, use a ferramenta equivalente do plugin de Chrome, pela função descrita na tabela.
> **Nunca** use o navegador integrado do agente nem o Playwright: só o Chrome do usuário tem a
> sessão do Teams.

## 1. Ferramentas do navegador

| Função | Claude in Chrome | Uso nesta skill |
|---|---|---|
| Ver abas abertas | `tabs_context_mcp` | achar a aba do Teams |
| Abrir/navegar | `navigate` | abrir o Teams numa aba própria |
| Ler a página | `get_page_text`, `read_page`, `find` | ler resultados, agenda, achar botões |
| Clicar, digitar, rolar, capturar tela | `computer` | abrir chats, buscar, compor mensagem |
| Executar JavaScript | `javascript_tool` | instalar o `teams_chat.js`, ler chats |
| Agrupar ações | `browser_batch` | rolagens com captura (transcrição da Recap) |

Limites conhecidos:

- O retorno do JavaScript trunca em **~1000 caracteres**. Para textos grandes, mostre num
  `<pre>` sobre a página e leia com `get_page_text` (~34 mil caracteres por vez) — o
  `teams_chat.js` já faz isso (`__teams.exibir`).
- **Clique sempre pela ferramenta de clique**, nunca com `.click()` no JavaScript: o clique via
  DOM não troca de chat no Teams e pode recolher a lista de conversas.
- Aba em segundo plano é desacelerada pelo Chrome: leituras longas ficam lentas, não erradas.
  Peça ao usuário para não mexer **na aba do agente** enquanto ela trabalha.
- Se o site pedir aprovação de acesso para a extensão, peça ao usuário e aguarde.

## 2. Tenant e destino no vault

O usuário trabalha em mais de um tenant. A tabela **"Tenants do Teams (teams-assist)"** do
`AGENTS.local.md` traz, por tenant: como reconhecê-lo, o endereço e a pasta de transcrições.

1. Se o usuário citou o tenant, use-o. Se não, deduza do contexto (cliente da issue, prefixo da
   ata, pessoa citada) e **confirme em uma linha** antes de agir.
2. Na aba do Teams, confira o tenant ativo (organização mostrada no menu da conta). Se for
   outro, troque pelo seletor de conta do Teams ou peça ao usuário — **nunca** opere no tenant
   errado.
3. Material sem escopo claro vai para a pasta geral da tabela.
4. Se a tabela não existir ou faltar o valor, pergunte (regra do `AGENTS.md`).

## 3. Consulta x alteração

| Tipo | Operações | Aprovação |
|---|---|---|
| **Consulta** | listar e ler chats, buscar, ler agenda, ler publicações, ler transcrição | não precisa |
| **Alteração** | enviar/responder/editar/apagar mensagem, iniciar chat, reagir, criar/alterar/cancelar evento, responder convite | **protocolo da seção 4, sempre** |
| **Download** | baixar `.vtt`/`.docx` da transcrição | pedir antes (vai para a pasta Downloads) |

Ler pode marcar mensagens como lidas: é efeito aceito da consulta, não alteração.

## 4. Protocolo de aprovação (toda alteração)

O Teams publica na hora: uma mensagem enviada não volta. Não há trava técnica nesta skill, a
trava é este protocolo. **Não pule nenhum passo, nem quando o usuário tiver pressa.**

1. **Prepare** a ação completa: tenant, destino (chat, pessoa com e-mail como o Teams mostra,
   ou evento) e o conteúdo final.
2. **Mostre** em bloco, exatamente como sairá:

   ```text
   ▶ ENVIAR MENSAGEM — tenant: <tenant>
   Para: <Nome> <e-mail>   (chat existente | chat novo)
   ---
   <texto exato>
   ---
   Responda "envia" para executar, ou diga o que mudar.
   ```

3. **Espere a confirmação explícita para aquela ação**: "envia", "pode enviar", "cria",
   "confirmo". Não valem: aprovação de uma ação anterior, "ok" a outra pergunta, ou a ordem
   inicial ("manda uma mensagem para…") — ela pede a preparação, não o envio.
4. Se o usuário mudar qualquer coisa, volte ao passo 2 com a versão nova.
5. **Execute** só o que foi aprovado. Antes do clique final (Enter/Enviar/Salvar), capture a tela
   e confira destinatário e conteúdo com o aprovado. Divergiu: pare, não envie, relate.
6. **Verifique** depois: a mensagem aparece no chat, ou o evento na agenda. Relate o resultado.
7. **Uma ação por aprovação.** Várias mensagens = vários blocos, cada um com sua confirmação.

Também valem:

- Sem texto definido pelo usuário, você **rascunha**; o rascunho segue o protocolo do mesmo jeito.
- Nada de envio por conta própria, nem "aproveitar" para responder outra mensagem vista na leitura.
- Senha, token ou dado sensível no conteúdo: avise antes de mostrar o bloco de aprovação.

## 5. Operações

| Operação | Referência |
|---|---|
| Preparar a aba, listar chats, ler um chat por período, buscar, ler agenda e publicações | `referencias/ler-e-buscar.md` |
| Enviar mensagem, iniciar chat, criar evento | `referencias/enviar-e-agendar.md` |
| Transcrição de reunião (download ou extração da tela) | `referencias/transcricao-reuniao.md` |

Leia a referência da operação antes de executá-la. Os caminhos `referencias/` e `scripts/` desta
skill são relativos a `.claude/skills/teams-assist/` (não confundir com o `scripts/` da raiz do
vault).

## 6. Integração com o vault

- **Pessoas:** ao gravar uma nota, troque o nome do autor pelo link da nota da pessoa, se
  existir em `Recursos/Pessoas/` (busque pelo nome e pelos aliases). Sem nota, nome simples.
  Ao procurar alguém no Teams, use o e-mail ou `@usuário` da nota da pessoa, quando houver.
- **Transcrições** (chat ou reunião) vão para a pasta do tenant, com o formato de
  `referencias/ler-e-buscar.md` §6. É material bruto: não resuma nem corrija.
- **Atas:** se o usuário pedir uma ata a partir de uma conversa ou reunião, crie o **rascunho**
  na `Inbox/` seguindo `templates/ATA - rascunho inbox.md` (ler o template antes), com a
  transcrição citada em `# Instruções para a IA de atas`. O resto é com a skill `processar-inbox`.
- **TODOs:** num TODO que pede contato com alguém, prepare a mensagem a partir dele e siga o
  protocolo. Depois do envio, **proponha** atualizar o TODO (não edite sem o usuário aceitar).
- **Privacidade:** conversa é material interno. Antes de gravar, procure senha, token e segredo
  no texto e mascare o valor, registrando que existe e onde. Nunca publique transcrição bruta no
  GitLab nem em wiki.

## 7. O que a skill nunca faz

- Alterar qualquer coisa no Teams sem o protocolo da seção 4.
- Digitar senha ou código de MFA. Se pedir login, pare e peça ao usuário que entre na aba.
- Mudar configurações do Teams, entrar em reuniões, aceitar ou recusar convites sem pedido e
  aprovação.
- Clicar em avisos do Teams ("Apply and restart", "Language changes detected"…): ignore.
