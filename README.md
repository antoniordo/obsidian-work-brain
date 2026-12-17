# obsidian-work-brain — notas de trabalho com Obsidian + Claude Code

Vault Obsidian para registro de trabalho diário (atas, reuniões, pessoas, issues), com a
configuração que permite ao [Claude Code](https://claude.ai/code) operá-lo via
[Obsidian CLI](https://github.com/obsidian-cli/obsidian-cli).

Este repositório guarda só a **estrutura** do vault (especificação, skills, templates, config
do Obsidian e pastas vazias). Notas e dados pessoais ficam fora: o `.gitignore` ignora tudo e
libera apenas o que está listado nele.

## Como instalar

1. Clone o repositório e abra a pasta como vault no Obsidian. Instale os plugins da comunidade
   listados em `.obsidian/community-plugins.json` (o Templater é obrigatório).
2. Crie a camada local, que nunca vai para o git:
   ```bash
   cp AGENTS.local.example.md AGENTS.local.md
   cp "Configuração do Vault.example.md" "Configuração do Vault.md"
   ```
   Troque os valores fictícios pelos seus nos dois arquivos (nome do vault, você, clientes e
   prefixos, host e repositório do GitLab, equipe da reunião diária).
3. Crie a nota do usuário principal em `Recursos/Pessoas/` (template `Pessoa`).

### Vault dentro de pasta sincronizada (OneDrive, Dropbox…)

Um `.git` dentro de pasta sincronizada costuma corromper. Mantenha o repositório fora dela
e deixe no vault só o arquivo-ponteiro:

```bash
git clone --separate-git-dir ~/repos/obsidian-work-brain.git <url> <pasta-do-vault>
```

### Proteção contra vazamento

Antes de contribuir, instale o hook [`scripts/git-hooks/pre-commit`](scripts/git-hooks/pre-commit).
Ele bloqueia o commit de arquivos adicionados com `git add -f` e de qualquer termo listado em
`.git/info/denylist` (seu nome, cliente, colegas, host do GitLab…) — a denylist fica dentro do
diretório do git, que nunca é versionado.

```bash
cp scripts/git-hooks/pre-commit "$(git rev-parse --git-dir)/hooks/"
chmod +x "$(git rev-parse --git-dir)/hooks/pre-commit"
$EDITOR "$(git rev-parse --git-dir)/info/denylist"   # um termo por linha
```

## Onde está a especificação

**[`AGENTS.md`](AGENTS.md) é a fonte única da verdade** sobre convenções: nomes de arquivo,
frontmatter, tags obrigatórias, estrutura do corpo das atas, pastas e regras de operação.
O `CLAUDE.md` apenas o inclui.

> Este README é orientação de entrada: o que existe, como rodar, qual o fluxo.
> **Não repita aqui o que está no `AGENTS.md`** — duas cópias divergem, e foi o que já
> aconteceu com o antigo `docs/vault-structure.md`, removido por estar desatualizado.

## Pré-requisitos

| Dependência | Para quê |
|---|---|
| [Obsidian CLI](https://github.com/obsidian-cli/obsidian-cli) | Comandos `obsidian.exe` (binário Windows, chamado do WSL) |
| [Claude Code](https://claude.ai/code) | Executar as skills |
| [glab CLI](https://gitlab.com/gitlab-org/cli) autenticado | Publicar atas e importar issues do GitLab |
| `python3` | `scripts/vtt_compress.py`, usado na ingestão de transcrições |

Nome e caminho do vault vêm do `AGENTS.local.md` (marcadores `{VAULT}` e `{VAULT_PATH}`).

## Fluxo de trabalho

```
     anota rápido                 processa                publica              fecha o dia
  ┌────────────────┐       ┌──────────────────┐    ┌────────────────┐   ┌──────────────────────┐
  │  Inbox/        │  ───► │ processar-inbox  │──► │ atas-publicar  │─► │ atas-relatorio-horas │
  │  ATA - ...     │       │                  │    │                │   │                      │
  └────────────────┘       └──────────────────┘    └────────────────┘   └──────────────────────┘
   template "ATA -          rascunho vira ata        comentário na        comandos /spend por
   rascunho inbox"          formal; demais notas      issue do GitLab      participante
                            vão à pasta correta
```

1. **Capturar** — durante o trabalho, criar um rascunho na `Inbox/` com o template
   `ATA - rascunho inbox`. Qualquer outra nota nova (pessoa, empresa, issue) também pode
   ser largada na `Inbox/`.
2. **Processar** — `processar-inbox` tria a pasta inteira: rascunhos `ATA -*` viram atas formais
   (com arquivamento do material fonte), e as demais notas são revisadas e movidas ao seu
   destino. Nada é alterado sem sua aprovação.
3. **Publicar** — `atas-publicar` envia a ata como comentário na issue do GitLab e preenche
   o `link_nota`.
4. **Reportar** — `atas-relatorio-horas` extrai as horas por participante e monta os
   comandos `/spend`.

## Skills disponíveis

| Skill | O que faz |
|---|---|
| `processar-inbox` | Tria a `Inbox/`: rascunhos viram atas; demais notas são revisadas e arquivadas no lugar certo |
| `atas-publicar` | Publica uma ata como comentário em issue do GitLab |
| `atas-relatorio-horas` | Relatório de horas por participante a partir das atas de uma data |
| `importar-issue-gitlab` | Cria a nota de uma issue do GitLab no vault |
| `gitlab-assist` | Operações gerais com issues do GitLab via `glab` |
| `teams-assist` | Teams pelo Chrome do usuário: ler e buscar chats, agenda, transcrições; enviar e agendar com aprovação |

As skills moram em `.claude/skills/` (onde o Claude Code as descobre) e estão espelhadas em
`.agents/skills/` — um `SKILL.md` de 1 linha por skill, apontando para a versão real, só para
o Codex encontrá-las no local que ele procura. O conteúdo é o mesmo dos dois lados.

## Estrutura

```
<vault>/
├── AGENTS.md                        # Especificação: convenções, frontmatter, regras
├── CLAUDE.md                        # Só inclui o AGENTS.md
├── AGENTS.local.example.md          # Modelo do AGENTS.local.md (local, fora do git)
├── Configuração do Vault.example.md # Modelo da config lida pelos templates (local, fora do git)
├── README.md                        # Este arquivo
├── docs/
│   └── obsidian-cli-cheatsheet.md   # Referência completa do Obsidian CLI
├── scripts/
│   ├── git-hooks/pre-commit         # Hook contra vazamento de dados
│   └── vtt_compress.py              # Compacta transcrições .vtt para uso nas atas
├── templates/                       # Templates do Templater
├── .claude/
│   ├── settings.json                # Permissões de leitura (obsidian.exe, glab)
│   └── skills/                      # As 6 skills da tabela acima (Claude Code)
└── .agents/
    └── skills/                      # Ponteiros para .claude/skills/ (Codex)
```

As pastas de conteúdo do vault (`Atas de Trabalho/`, `Recursos/`, `Inbox/`, `TODOs/`…)
estão documentadas na tabela de pastas do [`AGENTS.md`](AGENTS.md).

## Templates (Templater)

Cada template prompta os dados, renomeia a nota via `tp.file.rename()` e gera o conteúdo na
mesma execução — não existe template de "Título" separado. Data e Período usam
`tp.system.prompt` já preenchido (data atual, período calculado pela hora) e editável, para
permitir notas retroativas.

| Template | Uso |
|---|---|
| `ATA - rascunho inbox.md` | Rascunho rápido de ata na `Inbox/` |
| `Trabalho Realizado.md` | Ata de trabalho de um dos `clientes` da configuração |
| `Reunião Diária.md` | Ata de reunião diária (`daily_*` da configuração) |
| `Atualização de Atas.md` | Ata `GER` de atualização/redação de atas |
| `Issue.md` | Nota de issue do GitLab (`Recursos/issues-gitlab/`) |
| `Pessoa.md` | Nota de pessoa (`Recursos/Pessoas/`) |
| `TODO.md` | Tarefa avulsa (`TODOs/`) |
| `Daily.md` | Nota diária (`Daily/`) |

> Os templates leem seus dados (você, clientes, GitLab, equipe) da nota `Configuração do Vault`.

> `Empresa - Conteúdo Nota.md` e `Project - Conteúdo Nota.md`
> ainda usam o padrão antigo (Título + Conteúdo separados) e não foram migrados.

## Comandos CLI rápidos

```bash
# Ler nota
obsidian.exe read "path=Atas de Trabalho/2026/NomeDaNota.md" "vault={VAULT}"

# Buscar
obsidian.exe search "query=kubernetes" "path=Atas de Trabalho" "vault={VAULT}"

# Listar atas de um dia
obsidian.exe search "query=data: 2026-03-06" "vault={VAULT}"

# Mover nota (atualiza os backlinks)
obsidian.exe move "path=Inbox/NomeDaNota.md" "to=Recursos/Pessoas/" "vault={VAULT}"

# Abrir no Obsidian
obsidian.exe open "path=Atas de Trabalho/2026/NomeDaNota.md" "vault={VAULT}"
```

> [!WARNING] Para **criar** nota com frontmatter, não use `obsidian.exe create`
> Ele falha em silêncio (código 0, nenhum arquivo, nenhum erro) quando o `content=` contém
> aspas duplas — o caso de todo frontmatter de ata. Grave o `.md` direto no disco do vault;
> o Obsidian detecta pelo filesystem watcher. Detalhes e alternativa em
> [`docs/obsidian-cli-cheatsheet.md`](docs/obsidian-cli-cheatsheet.md).

Referência completa dos comandos: [`docs/obsidian-cli-cheatsheet.md`](docs/obsidian-cli-cheatsheet.md).
