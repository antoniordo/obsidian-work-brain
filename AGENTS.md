# Projeto: Notas de Trabalho no Obsidian

Este projeto usa o **Obsidian CLI** para criar e gerenciar notas de trabalho no vault **`{VAULT}`**.

## Configuração local

Os dados de cada vault (nome, pessoas, cliente, empresa, GitLab) ficam fora do git, em dois
arquivos locais:

- **`AGENTS.local.md`** — valores dos marcadores usados neste arquivo e nas skills. Criar a
  partir de `AGENTS.local.example.md`.
- **`Configuração do Vault.md`** — os mesmos dados no frontmatter, lidos pelos templates do
  Templater e pelo script `atas-publicar`. Criar a partir de `Configuração do Vault.example.md`.

| Marcador | Significado |
|---|---|
| `{VAULT}` | Nome do vault |
| `{VAULT_PATH}` | Caminho do vault no disco |
| `{EMPRESA}` | Empresa do usuário |
| `{USUARIO_PRINCIPAL}` | Wikilink da nota do usuário principal |
| `{GITLAB_HOST}` | Host do GitLab |
| `{GITLAB_REPO_PADRAO}` | Repositório padrão das issues |

Sempre substituir o marcador pelo valor do `AGENTS.local.md` antes de executar um comando ou
gravar uma nota. Se o valor não estiver lá, perguntar.

> Esta regra vale para qualquer agente que leia este arquivo — Claude Code, Codex ou outro —,
> não só para quem carrega `AGENTS.local.md` automaticamente. Ler o arquivo antes de agir.

## Vault

- **Nome:** `{VAULT}`
- **Caminho:** `{VAULT_PATH}`
- **Parâmetro CLI:** sempre usar `vault={VAULT}` em todos os comandos

## Convenção de Nomes das Atas

```
{PREFIXO}-YYYY-MM-DD - Período - Título da Nota.md
```

- `{PREFIXO}` — 3 letras que indicam o contexto da nota (tabela real no `AGENTS.local.md`; abaixo, exemplo)
- `YYYY-MM-DD` — data da atividade
- `Período` — `Manhã` ou `Tarde`
- `Título` — descrição breve do trabalho/reunião

### Prefixos

| Prefixo | Contexto                                                      | Tag de identificação   |
| ------- | ------------------------------------------------------------- | ---------------------- |
| `CLI`   | Trabalho no cliente **Cliente X**                             | `cliente-x`            |
| `GER`   | Trabalho **geral/operacional** (redigir atas, reunião diária) | *(sem tag de cliente)* |
| `EMP`   | Notas internas da **empresa** (não pertence a cliente)        | `empresa-x`            |

**Exemplos:**
- `CLI-2026-03-02 - Manhã - Encerramento Milestone Fevereiro 2026.md`
- `GER-2026-03-02 - Manhã - Atualizando atas.md`
- `GER-2026-01-26 - Manhã - Reunião Diária.md`
- `EMP-2026-01-30 - Manhã - Reunião com gestor de carreira.md`
- `EMP-2026-02-04 - Tarde - Reunião Mensal Interna.md`

## Estrutura de Pastas

| Pasta | Uso |
|---|---|
| `Atas de Trabalho/YYYY/` | Notas diárias de trabalho e reuniões |
| `Daily/` | Notas diárias do Obsidian |
| `Projetos/` | Projetos ativos (estilo método PARA) |
| `Recursos/` | Base de conhecimento geral (estilo método PARA) |
| `Recursos/Pessoas/` | Notas de pessoas; arquivos nomeados com o nome completo (ex: `Fulano de Tal.md`), com o `@usuário` como alias |
| `Recursos/Entidades/Empresas/` | Notas de empresas |
| `Recursos/issues-gitlab/` | Notas de issues do GitLab |
| `Recursos/Ideias/` | Documentos de ideia/design do próprio vault; nomeados `YYYY-MM-DD - Título.md` |
| `templates/` | Templates do Templater |
| `TODOs/` | Tarefas avulsas (sistema auxiliar de to-dos; painel em `📌 TODOs.md`) |
| `Inbox/` | Notas que serão processadas posteriormente antes de entrar na estrutura padronizada |
| `Arquivo/` | Diretório raiz de arquivamento de notas |
| `Arquivo/Material-Fonte-Atas-Trabalho` | Arquivamento de notas de atas de trabalho que foram processadas por IA de forma a manter o conteúdo original para reprocessamento futuro |

Pastas específicas de cada vault (cliente, empresa) estão no `AGENTS.local.md`.

### Onde gravar documentos de ideia/design

- **Ideia sobre o próprio vault** (estrutura, skills, templates, automações daqui) → `Recursos/Ideias/`, com frontmatter (`tags: [ideia]`, `data`, `status`).
- **Ideia sobre um sistema em código** → `docs/ideas/` **do repositório daquele sistema**, nunca neste vault.

> Vale inclusive quando uma skill sugerir outro caminho: a skill `brainstorming` grava em `docs/ideas/` por padrão — neste vault, redirecionar para `Recursos/Ideias/`.

## Frontmatter das Atas

O frontmatter varia conforme o prefixo da nota (o `AGENTS.local.md` indica qual modelo cada prefixo segue).

### CLI — Cliente
```yaml
---
tags:
  - cliente-x
  - "#atas"
  - ano2026
  - março
  - mar/2026
data: 2026-03-02
periodo: Manhã
duracao: 1h 30m
issue: "[[Issue 1234 - Exemplo de Nota Relacionada]]"   # wikilink completo da issue principal
relacionados: []   # outras notas relacionadas (não a issue principal)
link_nota: ""   # URL do comentário publicado no GitLab (preenchido após publicação)
---
```

> **Campo `issue`:** deve ser sempre o wikilink completo para a nota de issue — nunca apenas o número.
> O campo `issue` é separado de `relacionados:` — ambos devem coexistir quando houver issue e outras notas relacionadas.

### EMP — Interno da empresa
```yaml
---
tags:
  - empresa-x
  - "#atas"
  - ano2026
  - março
  - mar/2026
data: 2026-03-02
periodo: Manhã
duracao: 1h
relacionados: []
---
```

### GER — Geral/Operacional
```yaml
---
tags:
  - "#atas"
  - ano2026
  - março
  - mar/2026
data: 2026-03-02
periodo: Manhã
duracao: 1h
relacionados: []
---
```
> Para reuniões diárias GER, adicionar também a tag `#reunioes`.

### Tags obrigatórias (todas as notas)
- `#atas` — tipo da nota
- `ano{YYYY}` — ex: `ano2026`
- `{mês por extenso}` — ex: `março`
- `{3letras}/{YYYY}` — ex: `mar/2026`

**Sempre em português** — as tags de mês nunca são geradas em inglês (`September`, `Sep/2026`):

| Mês | Tag mês | Tag abreviada |
|---|---|---|
| Janeiro | `janeiro` | `jan/{YYYY}` |
| Fevereiro | `fevereiro` | `fev/{YYYY}` |
| Março | `março` | `mar/{YYYY}` |
| Abril | `abril` | `abr/{YYYY}` |
| Maio | `maio` | `mai/{YYYY}` |
| Junho | `junho` | `jun/{YYYY}` |
| Julho | `julho` | `jul/{YYYY}` |
| Agosto | `agosto` | `ago/{YYYY}` |
| Setembro | `setembro` | `set/{YYYY}` |
| Outubro | `outubro` | `out/{YYYY}` |
| Novembro | `novembro` | `nov/{YYYY}` |
| Dezembro | `dezembro` | `dez/{YYYY}` |

### Tags de identificação (por prefixo)
- Cada prefixo tem sua tag de identificação (tabela do `AGENTS.local.md`) — ex.: `cliente-x` para `CLI-`, `empresa-x` para `EMP-`
- *(sem tag de cliente)* — notas `GER-`

### Tags contextuais opcionais
- `#reunioes` — reuniões diárias GER
- `#atas_das_atas` — atas cujo tema seja a atualização/redação/revisão de atas (ex: "Atualizando atas", "Redação de atas")

## Estrutura do Corpo das Atas

```markdown
# Título Expressivo da Atividade ou Reunião
## Dados gerais
- **Data:**  DD/MM/YYYY
- **Período:** Manhã | Tarde
- **Participantes:**
	- {USUARIO_PRINCIPAL}

## Tarefa ou Tópico Principal
<!-- Cada tarefa ou tópico distinto recebe seu próprio ## -->

## Próximos Passos
- [ ] Ação pendente — responsável

## Estimativa de conclusão
N dia(s)

> [!NOTE] Interno {EMPRESA}
> Conteúdo reservado, não publicar no GitLab.
```

### Regras de estrutura

- **Título (`#`):** usar o nome da reunião ou tema central da atividade — nunca o genérico "Trabalho Realizado". "Trabalho Realizado" só é aceitável quando não há título mais específico.
- **Seções (`##`):** cada tarefa ou tópico distinto recebe seu próprio `##`. Usar `## Descrição` apenas para conteúdo verdadeiramente genérico sem subtarefas.
- **Próximos Passos e Estimativa de conclusão:** as seções `## Próximos Passos` e `## Estimativa de conclusão` são fundamentais. Sempre que estiverem presentes na fonte (ou variações como "Previsão de Término", "Prazo"), preservá-las na ata — **nunca omitir**. Normalizar o título da seção de prazo para `## Estimativa de conclusão`.
- **Callout interno:** blocos `> [!NOTE] Interno {EMPRESA}` devem ser preservados na ata ao final do corpo, separados do conteúdo público. Não serão publicados no GitLab.
- **Participantes:** antes de linkar um participante, verificar se existe nota em `Recursos/Pessoas/`:
  ```bash
  obsidian.exe search "query=Nome" "path=Recursos/Pessoas" "vault={VAULT}"
  ```
  - Se existir: usar `[[NomeDaNota]]` ou `[[NomeDaNota|Apelido]]`
  - Se não existir: manter nome simples sem link

## Usuário Principal

- Link no Obsidian: `{USUARIO_PRINCIPAL}` (ver `AGENTS.local.md`)

## Comandos CLI Disponíveis

Consulte `docs/obsidian-cli-cheatsheet.md` para referência completa.

## Skills

Ficam em `.claude/skills/` (onde o Claude Code as descobre). Também estão espelhadas em
`.agents/skills/` — um `SKILL.md` de 1 linha por skill, redirecionando para a versão real —
só para o Codex, que procura skills nessa outra pasta, encontrá-las. Mesmo conteúdo nos dois
lugares; editar sempre em `.claude/skills/`.

## Integração com GitLab

Ver skill `atas-publicar` para publicar atas no GitLab (formatação, upload de imagens, `link_nota` e `/spend` automatizados).

## Notas Protegidas (prefixo `!`)

Notas cujo nome começa com `!` contêm conteúdo sensível ou privado e **não devem ter seu corpo lido pela IA**.

**Exemplos:** `!EMP-2026-02-06 - Manhã - Reunião com gestor.md`, `!CLI-2026-03-10 - Tarde - Conversa Pessoal.md`

**Regras:**
- **Nunca ler nem exibir o corpo** de notas com prefixo `!`
- O frontmatter pode ser lido para verificar relacionamentos (backlinks, `issue`, `relacionados`)
- Ao encontrar uma dessas notas em qualquer operação, informar: `"A nota [[!Nome]] contém conteúdo sensível e não será lida. Verifique manualmente se necessário."`
- Ao listar arquivos ou resultados de busca, exibir o nome normalmente — apenas o conteúdo é protegido

## Regras Importantes

1. **Sempre** use `vault={VAULT}` em todos os comandos obsidian
2. Notas de trabalho vão em `Atas de Trabalho/{ANO_ATUAL}/`
3. O ano atual deve ser determinado pela data do sistema
4. Ao criar notas, gere o frontmatter completo com todas as tags obrigatórias
5. Ao abrir nota após criar, use `obsidian.exe open` para abrir no Obsidian
6. **Nunca use `obsidian.exe create` para notas com frontmatter** — ele falha silenciosamente quando o `content=` contém aspas duplas (`"#atas"`, `issue: "[[...]]"`). Grave o `.md` direto no disco do vault (heredoc, UTF-8/LF); o Obsidian detecta pelo filesystem watcher. Ver `docs/obsidian-cli-cheatsheet.md`
7. **Nunca inventar conteúdo.** Se um dado não está na fonte, não preencha por dedução — pergunte, ou sinalize a lacuna explicitamente na nota. Uma ata vira registro oficial de horas no GitLab; informação inventada aqui vira informação errada lá.
8. **Ao editar nota existente, altere apenas o que foi pedido.** Preservar o texto original do autor — não reescrever frases, não "melhorar" seções vizinhas, não reformatar o que já está lá. Correções de conteúdo só com aprovação explícita de quem pediu.
