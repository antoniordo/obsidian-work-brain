---
name: processar-inbox
description: 'Use esta skill quando o usuário quiser processar a pasta Inbox do Obsidian — tanto os rascunhos de ata quanto qualquer outra nota à espera de destino. Acione quando o usuário disser "processar inbox", "triar inbox", "ingerir atas", "processar atas da inbox", "arquivar notas da inbox", ou qualquer variação que implique transformar notas brutas da Inbox em atas formais ou levá-las ao seu lugar definitivo no vault.'
---

# Processar a Inbox

Skill para triar a pasta `Inbox` do vault: transformar rascunhos em atas formais e levar as demais notas ao seu lugar definitivo.

> Renomeada de `atas-inbox` em 11/09/2026, quando deixou de tratar apenas rascunhos de ata
> e passou a triar a Inbox inteira. Atas anteriores a essa data citam o nome antigo.

A Inbox é o ponto de entrada de tudo. Cada nota segue um de dois fluxos:

- **Fluxo A — rascunhos de ata** (`ATA -*`): geram uma ata nova e um slide de resumo, arquivam o material fonte e a nota original é excluída. Ver seção 2.
- **Fluxo B — notas já estruturadas** (pessoas, empresas, atas prontas, issues…): são revisadas e movidas para a pasta correta, sem regeneração de conteúdo. Ver seção 3.

---

## 1. Triar a Inbox

```bash
obsidian.exe files "vault={VAULT}" "folder=Inbox" "ext=md" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

Ignorar a subpasta `attachments/` — só notas `.md` são triadas. Se nenhuma nota for encontrada, informar o usuário e encerrar.

Classificar cada nota pela **tabela de tipos** abaixo, lendo o frontmatter quando o nome não for suficiente.

### Tabela de tipos e destinos

| Tipo | Sinais | Destino |
|---|---|---|
| Rascunho de ata | nome começa com `ATA -` | Fluxo A (seção 2) |
| Ata final | nome `{PREFIXO}-YYYY-MM-DD - {Manhã\|Tarde} - Título` **ou** tag `#atas` | `Atas de Trabalho/{ano do campo data}/` |
| Pessoa | tag `pessoa` + `# Informação pessoal` | `Recursos/Pessoas/` |
| Empresa | tag `#empresa` + `# Informação da empresa` | `Recursos/Entidades/Empresas/` |
| Issue GitLab | frontmatter `numero_issue` **ou** nome `Issue {N} - ...` | `Recursos/issues-gitlab/` |
| TODO | tag `todo` + `status:` / `prioridade:` | `TODOs/` |
| Nota diária | nome `YYYY-MM-DD` | `Daily/` |
| Projeto | sem padrão estável no vault | **sempre confirmar o destino com o usuário** |
| Não identificado | nenhum sinal acima | perguntar; sem resposta conclusiva, permanece na Inbox |

> `{PREFIXO}`: um dos prefixos da tabela do `AGENTS.local.md`. Tipos adicionais deste vault, se houver, estão na seção
> "Tipos de nota adicionais" do `AGENTS.local.md` — incluí-los nesta triagem.

> Os formatos de referência estão em `templates/` (`Pessoa.md`, `Empresa - Conteúdo Nota.md`, `Issue.md`, `TODO.md`).

Exibir o quadro da triagem e perguntar uma única vez:

```
Triagem da Inbox:

| # | Nota | Tipo | Destino | Fluxo |
|---|---|---|---|---|
| 1 | ATA - Título da ata | Rascunho de ata | Atas de Trabalho/2026/ | A — gerar ata |
| 2 | Fulano de Tal | Pessoa | Recursos/Pessoas/ | B — revisar e mover |
| 3 | GER-2026-09-11 - Manhã - Título | Ata final | Atas de Trabalho/2026/ | B — revisar e mover |

Há {N} notas para processar. Alguma quer pular? (informe os números separados por vírgula, ou pressione Enter para processar todas)
```

Registrar quais notas serão puladas (se houver). Processar o restante em sequência, na ordem do quadro, sem novas confirmações de seleção.

---

## 2. Fluxo A — rascunhos de ata (`ATA -*`)

Para cada nota classificada como **rascunho de ata** (em ordem), repetir o ciclo abaixo.

### 2a. Abrir e ler a nota

Antes de processar, abrir a nota no Obsidian para o usuário acompanhar:

```bash
obsidian.exe open "path=Inbox/{NOME_DO_ARQUIVO}.md" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

Em seguida, ler o conteúdo:

```bash
obsidian.exe read "path=Inbox/{NOME_DO_ARQUIVO}.md" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

### 2b. Verificar tag `#todo`

Se a nota contiver `#todo`, **pular automaticamente** sem perguntar:

```
⚠️  "ATA - [Nome da nota]" contém #todo — pulando. Corrija os pendentes e reexecute.
```

Registrar a nota na lista de "pendências" para o resumo final. Avançar para a próxima nota.

### 2c. Verificar subtópico de instruções

Se a nota contiver o subtópico `## Instruções para a IA de atas` (ou variação), **ler seu conteúdo como contexto adicional**, mas **não incluí-lo na ata final** (no material fonte do passo 2i ele é preservado).

Instruções nesse subtópico podem conter:
- Descrições adicionais de contexto
- Caminhos para arquivos de transcrição (`.vtt`, `.txt`)
- Orientações específicas para a geração da ata

### 2d. Processar arquivos VTT (se houver)

Se o subtópico de instruções referenciar um arquivo `.vtt`:

```bash
python3 scripts/vtt_compress.py {CAMINHO_DO_ARQUIVO.vtt}
```

> O caminho do script é relativo à **raiz do projeto** (`scripts/vtt_compress.py`), não à pasta da skill.
> A VTT costuma ser um anexo no vault (ex: `Recursos/Transcrições/`). Pode-se passar o caminho do arquivo diretamente — o usuário mantém a VTT como anexo no Obsidian para histórico.

Usar a saída (`[HH:MM:SS] Speaker: texto`) como transcrição complementar ao gerar a ata.

### 2e. Coletar metadados

Verificar quais dos campos abaixo estão **ausentes** na nota. Se algum estiver faltando, fazer **uma única pergunta consolidada** com todos os campos ausentes:

```
Preciso de alguns dados para montar a ata:
- Prefixo (ver tabela de prefixos do AGENTS.local.md):
- Data (YYYY-MM-DD):
- Período (Manhã / Tarde):
- Duração (ex: 2h, 1h 30m):
- Issue relacionada (wikilink completo ou "nenhuma"):
```

Se todos os campos já estiverem presentes na nota, avançar sem perguntar.

### 2f. Gerar a ata

Produzir a ata com base no conteúdo da nota Inbox, respeitando:

**Diretrizes de conteúdo:**
- Não inventar informações ausentes — sinalizar explicitamente se algo estiver ambíguo
- Usar linguagem profissional e impessoal
- Organizar o conteúdo de forma clara e objetiva
- Fidelidade aos registros originais (a nota Inbox pode ter erros de português ou anotações rápidas — revisar ao redigir)

**Estrutura obrigatória da ata:**

```markdown
# {Título expressivo da reunião ou atividade}

## Dados gerais
- **Data:** {DD/MM/YYYY}
- **Período:** {Manhã|Tarde}
- **Participantes:**
	- {USUARIO_PRINCIPAL}

## Resumo Executivo
{Resumo conciso para apresentação verbal em até 2 minutos:
o que foi realizado, a decisão ou resultado principal, o que vem a seguir.
Não repetir data, período ou participantes.}

{Demais seções conforme o conteúdo — tarefas distintas em ## próprio; ## Descrição apenas para conteúdo genérico}
```

> **Atenção ao título:** usar título expressivo da reunião/atividade como `#` principal. Evitar o genérico "Trabalho Realizado".

> **Estrutura de tópicos:** tarefas distintas usam `##` próprio. `## Descrição` apenas para conteúdo genérico.

> **Próximos Passos e Estimativa de conclusão (obrigatório):** se a nota fonte contiver próximos passos/ações pendentes ou um prazo/estimativa, **nunca omitir** — reproduzir nas seções `## Próximos Passos` e `## Estimativa de conclusão` da ata (normalizar variações como "Previsão de Término"/"Prazo" para `## Estimativa de conclusão`).

> **Callouts internos:** preservar callouts `[!NOTE] Interno {EMPRESA}` na ata, separados do conteúdo público.

> **Referências a imagens:** incluir imagens referenciadas na nota (ex: `![[arquivo.png]]`) diretamente na ata — usar o wikilink original.

**Verificação de Próximos Passos e Estimativa de conclusão (alerta de revisão):** antes de exibir a ata, verificar essas duas seções e alertar o usuário — sem inventar dados:
- **Ausentes:** se a nota fonte não trouxe próximos passos e/ou estimativa de conclusão, avisar quais faltam (é normal nem toda ata ter; o alerta é só para conferência na revisão).
- **Incoerentes:** se existirem mas estiverem vagos ou contraditórios com o conteúdo (ex: ações sem responsável, estimativa incompatível com o que foi descrito), apontar qual e por quê.
- Perguntar se deve registrar como "não definido", complementar com informação do usuário, ou deixar como está.

Exibir a ata gerada ao usuário e perguntar: **"A ata está correta? (aprovar / editar / refazer)"**
- `editar` — aguardar as correções do usuário e aplicar
- `refazer` — aguardar nova instrução e regerar
- `aprovar` — continua para o slide

### 2g. Gerar o slide de resumo

Com a ata aprovada, gerar um slide em PNG (1920×1080) que resume a ata para ser mostrado na
reunião diária. É um **resumo visual em formato de relatório**: blocos temáticos com tópicos
curtos, não um roteiro de fala. O estilo é neutro (fundo cinza-claro, cards brancos), para ficar
bem tanto no tema claro quanto no escuro do Obsidian.

**Fonte do conteúdo:** só a ata aprovada, nunca a nota da Inbox nem dedução. Vale a regra 7 do
`AGENTS.md`: nada que não esteja na ata.
- **Não entra:** callouts `[!NOTE] Interno {EMPRESA}`, caminhos locais, credenciais, IPs e o
  conteúdo de notas protegidas (`!`).
- **Números:** só os que aparecem na ata. Uma contagem derivada (ex.: "3 MRs integrados") só se
  for trivial de conferir, e deve ser avisada ao usuário.
- **Selo de status:** só quando a ata deixa o estado claro (ex.: issue encerrada → `ok`;
  próximos passos em aberto, à espera de terceiros ou reunião sem decisão → `warn`). Na dúvida,
  omitir o selo.
- **Próximos passos e pendências:** se a ata os tiver, precisam aparecer no slide.

**Escolher o modelo** em `.claude/skills/processar-inbox/assets/`:

| Modelo | Quando usar | Estrutura |
|---|---|---|
| `slide-etapas.html` | Entrega feita em sequência (correção, implantação, migração) | 3 ou 4 etapas com setas + faixa "Resultado" (2 a 4 números) e card âmbar "Atenção/Pendente" |
| `slide-topicos.html` | Reunião, alinhamento, análise | 3 cards de tópicos + card largo (Próximos passos/Propostas/Decisões) + card âmbar (Em aberto/Atenção/Marco) |

**Regras de redação:**
- Título: o título da ata, encurtado se passar de duas linhas.
- Subtítulo: uma frase tirada do `## Resumo Executivo`.
- Cada card: um título de 1 a 3 palavras e **no máximo 3 tópicos**, de até ~15 palavras, com o
  termo-chave em `<b>`. Detalhe técnico (hash de commit, digest, número de build, caminho) só
  se for o ponto central do tópico.
- Rodapé: participantes pelo apelido à esquerda; prefixo e issue/projeto à direita.

**Gerar o PNG:**
1. Copiar o modelo escolhido para uma pasta temporária **fora do vault** e preencher os `{{...}}`.
   Manter `{{CSS}}` como está, porque o script injeta o `assets/slide.css` ali.
2. Renderizar direto na pasta de anexos da ata (`attachmentFolderPath` do vault: `./attachments`):

```bash
python .claude/skills/processar-inbox/scripts/render_slide.py "{HTML_TEMPORARIO}" "Atas de Trabalho/{ANO}/attachments/Slide - {NOME_DA_ATA}.png"
```

> No Windows o comando é `python` (o `python3` não existe). O script procura Edge ou Chrome,
> usa um perfil temporário, espera o PNG ser gravado e encerra o navegador. Sai com código 1 se
> o PNG não for gerado.

3. Ver o PNG (ler a imagem) antes de mostrar ao usuário: texto cortado, card transbordando ou
   muito vazio → ajustar o HTML e renderizar de novo.
4. Abrir o PNG no visualizador padrão para o usuário conferir:

```powershell
Invoke-Item "Atas de Trabalho/{ANO}/attachments/Slide - {NOME_DA_ATA}.png"
```

Apontar o que foi interpretação (selo de status, contagens derivadas, títulos dos cards) e
perguntar: **"O slide está correto? (aprovar / editar / refazer / pular)"**
- `editar` — aplicar as correções, renderizar e mostrar de novo
- `refazer` — trocar de modelo ou reorganizar os blocos
- `pular` — apagar o PNG e salvar a ata sem o slide no corpo
- `aprovar` — continua para salvar

Apagar o HTML temporário depois de aprovar ou pular.

### 2h. Salvar a ata no vault

Montar o nome do arquivo: `{PREFIXO}-{YYYY-MM-DD} - {Período} - {Título}.md`

Montar o frontmatter conforme o prefixo (ver CLAUDE.md — seção "Frontmatter das Atas").

Se o slide foi aprovado no passo 2g, embuti-lo no corpo, logo depois do parágrafo do
`## Resumo Executivo` e antes da seção seguinte, dentro de um callout **recolhido** (o `-` depois
do tipo), que se expande com um clique:

```markdown
## Resumo Executivo
{texto do resumo}

> [!note]- Slide de resumo
>
> ![[Slide - {NOME_DA_ATA}.png]]

## {Próxima seção}
```

> A linha `>` vazia entre o título e a imagem é obrigatória: fora do Obsidian (no GitLab, por
> exemplo) o callout vira uma citação comum, e sem ela o título "Slide de resumo" fica no mesmo
> parágrafo da imagem.

> Por estar no corpo, o slide é publicado no GitLab junto com a ata: o `atas-publicar` envia as
> imagens embutidas com `![[...]]`. É intencional, porque o slide faz parte do registro.

```bash
cat > "Atas de Trabalho/{ANO}/{NOME_DO_ARQUIVO}.md" <<'EOF'
{CONTEÚDO_COMPLETO}
EOF
```

> **Não usar `obsidian.exe create` para salvar a ata:** ele falha silenciosamente (exit 0, nenhum arquivo criado, nenhuma mensagem de erro) quando o `content=` contém aspas duplas — o caso de todo frontmatter de ata (`"#atas"`, `issue: "[[...]]"`, `relacionados: - "[[...]]"`). Gravar o arquivo direto no disco do vault com heredoc (caminho relativo à raiz do vault); o Obsidian detecta pelo filesystem watcher. UTF-8 com quebras LF.

Abrir a nota no Obsidian:

```bash
obsidian.exe open "path=Atas de Trabalho/{ANO}/{NOME_DO_ARQUIVO}" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

### 2i. Arquivar o material fonte

Criar uma nota de arquivo com o conteúdo original usado na geração (nota Inbox + transcrições, se houver), **preservando o subtópico `## Instruções para a IA de atas` na íntegra**:

- **Pasta:** `Arquivo/Material-Fonte-Atas-Trabalho/`
- **Nome:** `MF - {NOME_DA_NOTA_INBOX}.md` — ex: `MF - ATA - Título da ata.md`
- **Conteúdo:** callout de referência para a ata gerada + conteúdo original da nota Inbox

```markdown
> [!NOTE] Ata gerada
> [[{NOME_DA_ATA_GERADA}]]

---

{CONTEÚDO_ORIGINAL_DA_NOTA_INBOX}

## Transcrição
![[{NOME_DO_ARQUIVO_VTT}]]   <!-- apenas se houver VTT — referência ao anexo, não embutir o texto -->
```

> Remover outros wikilinks do material fonte — manter apenas o backlink no callout. Isso vale também para o subtópico de instruções: o texto é mantido na íntegra, só os links são removidos.
> **Não embutir o texto da transcrição** no arquivo fonte: a VTT é mantida como anexo no Obsidian. Referenciá-la com `![[arquivo.vtt]]`.

```bash
cat > "Arquivo/Material-Fonte-Atas-Trabalho/MF - {NOME_DA_NOTA_INBOX}.md" <<'EOF'
{CONTEÚDO_ARQUIVO}
EOF
```

> Gravar direto no disco pelo mesmo motivo do passo 2h — o conteúdo original pode conter aspas duplas.

### 2j. Excluir a nota da Inbox

Após arquivar o material, excluir a nota original automaticamente:

```bash
obsidian.exe delete "path=Inbox/{NOME_DO_ARQUIVO}.md" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

---

## 3. Fluxo B — notas já estruturadas

Notas que já chegam no formato final (ou quase). Aqui **não se gera conteúdo novo**: a nota é revisada e movida. Não há material fonte nem exclusão — é o mesmo arquivo, só muda de pasta.

Para cada nota classificada em um tipo do Fluxo B (em ordem), repetir o ciclo abaixo.

### 3a. Abrir e ler a nota

```bash
obsidian.exe open "path=Inbox/{NOME_DO_ARQUIVO}.md" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
obsidian.exe read "path=Inbox/{NOME_DO_ARQUIVO}.md" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

> **Notas protegidas (prefixo `!`):** não ler o corpo. Classificar apenas pelo nome e pelo frontmatter, informar ao usuário que a nota não será lida e pedir confirmação do destino antes de mover.

### 3b. Verificar tag `#todo`

Mesma regra do Fluxo A: se a nota contiver `#todo`, **pular automaticamente** e registrar em pendências para o resumo final.

```
⚠️  "{Nome da nota}" contém #todo — pulando. Corrija os pendentes e reexecute.
```

### 3c. Confirmar o tipo

Confirmar, com a nota lida, o tipo detectado na triagem. Se o tipo for ambíguo, for **Projeto**, ou o conteúdo contradisser a classificação inicial, perguntar o destino ao usuário antes de seguir.

### 3d. Revisar o conteúdo

Conferir a nota contra o padrão do seu tipo — **sem alterar nada ainda**.

**Checklist comum a todos os tipos:**
- frontmatter válido e sem placeholders do template (`TODO`, campos obrigatórios vazios)
- wikilinks resolvem — conferir os alvos e apontar links quebrados:
  ```bash
  obsidian.exe search "query={Nome do alvo}" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
  ```
- nome do arquivo segue a convenção do tipo
- **duplicata no destino** — mesmo nome de arquivo, ou mesmo identificador (`numero_issue`, data+período de ata)

**Por tipo:**

- **Ata final:**
  - tags obrigatórias: `#atas`, `ano{YYYY}`, mês por extenso **em português** (`setembro`) e `{3letras}/{YYYY}` (`set/2026`) — meses em inglês são desvio
  - tag de identificação conforme o prefixo (tabela do `AGENTS.local.md`); nenhuma para GER
  - `data`, `periodo` e `duracao` preenchidos; `issue` como wikilink completo quando for ata de cliente
  - `## Dados gerais` presente, participantes linkados a notas de `Recursos/Pessoas/`
  - `## Próximos Passos` e `## Estimativa de conclusão`: aplicar o mesmo alerta de revisão do passo 2f (ausentes ou incoerentes → avisar, sem inventar dados)
- **Pessoa:**
  - nome do arquivo = nome completo da pessoa
  - `# Informação pessoal` com Email e Empresa preenchidos
  - `[[Empresa]]` existe no vault
  - duplicata por nome ou alias
- **Empresa, Issue, TODO, Nota diária (e tipos adicionais do `AGENTS.local.md`):** campos mínimos do template correspondente em `templates/`.

### 3e. Diagnóstico e aprovação

Exibir tipo, destino e os desvios encontrados (ou "nenhum desvio"), com a correção proposta para cada um. Perguntar: **"aprovar / corrigir / pular"**
- `aprovar` — mover como está, sem alterar o conteúdo
- `corrigir` — aplicar as correções propostas e então mover
- `pular` — deixar na Inbox e registrar no resumo

> Nada é alterado sem `corrigir` explícito.

### 3f. Aplicar as correções aprovadas

Reescrever o arquivo **ainda na Inbox**, antes de mover:

```bash
cat > "Inbox/{NOME_DO_ARQUIVO}.md" <<'EOF'
{CONTEÚDO_CORRIGIDO}
EOF
```

> Mesmo motivo do passo 2h: `obsidian.exe create` falha silenciosamente com aspas duplas no conteúdo.

### 3g. Mover para o destino

```bash
obsidian.exe move "path=Inbox/{NOME_DO_ARQUIVO}.md" "to={PASTA_DESTINO}/" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
obsidian.exe open "path={PASTA_DESTINO}/{NOME_DO_ARQUIVO}.md" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

> `obsidian.exe move` atualiza os backlinks pelo próprio Obsidian e não passa `content=`, então não esbarra no problema das aspas.
> Anexos referenciados (`![[imagem.png]]`) permanecem em `Inbox/attachments/` — os wikilinks continuam resolvendo em qualquer pasta do vault.

---

## 4. Resumo final

Ao concluir todas as notas, exibir:

```
Processamento concluído.
- Atas criadas (Fluxo A): {N}
- Slides gerados: {N} — atas sem slide (pulado ou falha): {LISTA DE NOMES}
- Notas movidas (Fluxo B): {N} — {tipo → destino, por nota}
- Notas corrigidas antes de mover: {LISTA DE NOMES}
- Notas puladas (escolha do usuário): {N}
- Notas com pendências (#todo — reprocessar após corrigir): {LISTA DE NOMES}
- Notas que permaneceram na Inbox (tipo não resolvido): {LISTA DE NOMES}
```

Listar os arquivos criados e movidos com seus caminhos no vault.
