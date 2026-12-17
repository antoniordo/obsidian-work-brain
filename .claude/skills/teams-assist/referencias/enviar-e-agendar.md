# Enviar mensagens e criar eventos

Toda operação deste arquivo é **alteração**: siga o protocolo de aprovação do SKILL.md §4 em
todas, sem exceção.

> **Estado da validação.** Os passos de tela abaixo **ainda não foram validados** neste vault.
> Localize botões e campos pelo rótulo (`find`/`read_page`), não por posição. No primeiro uso,
> confira cada passo pela captura de tela e registre aqui o que mudou.

## 1. Armadilha principal: Enter envia

Na caixa de mensagem do Teams, **Enter envia**. Uma quebra de linha no texto digitado pode
disparar o envio antes da hora, com o texto pela metade.

- Digite **uma linha por vez** e, entre linhas, use **Shift+Enter**.
- Nunca digite um texto com `\n` dentro de uma única ação de digitação.
- Só aperte Enter (ou clique em **Enviar**) no passo final, depois da conferência.

Formatação: prefira texto simples. Listas com `- ` e negrito com `**` podem ou não ser
convertidas pelo Teams; confira na captura de tela antes de enviar e, se a formatação importar,
use o botão de formatação do Teams.

## 2. Mensagem em chat existente

1. Prepare e **aprove** (SKILL.md §4). No bloco, use o título exato do chat.
2. Abra o chat pela ferramenta de clique (ler-e-buscar.md §2).
3. Confira o título do chat aberto: tem de ser o do bloco aprovado.
4. Clique na caixa de mensagem e digite o texto aprovado (§1).
5. **Capture a tela** e compare a caixa de mensagem com o texto aprovado.
6. Enter / **Enviar**.
7. Capture a tela: a mensagem aparece no fim do chat. Relate ao usuário.

Já existe rascunho na caixa de mensagem (texto que não é seu)? Pare e pergunte: não apague nem
envie junto.

## 3. Iniciar chat com alguém

1. Identifique a pessoa: nota em `Recursos/Pessoas/` (e-mail ou `@usuário`) ou o que o usuário
   informar.
2. Prepare e **aprove**, com nome **e e-mail** da pessoa no bloco.
3. Antes de criar um chat novo, veja se já existe chat individual com ela (busca ou lista). Se
   existir, use-o (§2), sem precisar de nova aprovação, pois o destino é o mesmo.
4. Chat novo: botão de **novo chat** (ícone de lápis/“Novo chat”), campo **Para / To**: digite o
   e-mail (mais preciso que o nome) e escolha a sugestão.
5. **Homônimos ou várias sugestões:** pare e pergunte, mostrando nome, e-mail e cargo/empresa de
   cada opção. Nunca escolha por palpite.
6. Siga os passos 4–7 do §2.

Mensagem para **grupo** ou **canal**: só com o nome do grupo/canal dito pelo usuário e mostrado
no bloco de aprovação. Canal tem publicação (nova conversa) e resposta (dentro de uma
publicação): deixe claro no bloco qual das duas.

## 4. Responder, editar, apagar, reagir

Só quando pedido. No bloco de aprovação, mostre a mensagem-alvo (autor, hora, trecho) e a ação.
Use as ações do menu da mensagem (passar o mouse ou "Mais opções"). Apagar: confirme duas
vezes, pois não há como desfazer.

## 5. Criar evento

1. Reúna: título, data, início e fim (ou duração), participantes (com e-mail), se é reunião do
   Teams (online), local, descrição. **Não invente** dado ausente: pergunte.
2. Prepare e **aprove**:

   ```text
   ▶ CRIAR EVENTO — tenant: <tenant>
   Título: <título>
   Quando: <dd/mm/aaaa>, <hh:mm>–<hh:mm> (<fuso, se não for o local>)
   Participantes: <Nome> <e-mail>; …   (convites serão enviados)
   Reunião do Teams: sim | não     Local: <local>
   Descrição:
   <texto exato>
   ---
   Responda "cria" para executar, ou diga o que mudar.
   ```

3. Abra o app **Calendário** do Teams › **Nova reunião / New meeting**.
4. Preencha os campos. Participantes: digite o e-mail e escolha a sugestão (homônimo: pergunte).
5. Confira o **Assistente de agendamento** só se o usuário pedir disponibilidade; relate os
   conflitos antes de salvar.
6. **Capture a tela** do formulário e compare com o bloco aprovado.
7. **Enviar / Salvar** (com participantes o botão é "Enviar": os convites saem nessa hora).
8. Confira o evento na agenda e relate.

Sem participantes é só um compromisso na agenda do usuário, mas continua sendo alteração:
mesmo protocolo.

Alterar ou cancelar evento: abra o evento, mostre no bloco o estado atual e o novo (ou o
cancelamento, com a mensagem que vai aos participantes) e siga o protocolo.

## 6. Depois da alteração

- Relate o que foi feito, onde e quando.
- Se veio de um TODO, **proponha** atualizá-lo (status, nota do contato). Edite só se o usuário
  aceitar.
- Se o usuário quiser registrar o contato numa ata, siga o fluxo de rascunho (SKILL.md §6).
