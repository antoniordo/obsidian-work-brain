# Obsidian CLI — Cheatsheet

Referência rápida dos comandos do Obsidian CLI usados neste projeto.

> Sempre usar `vault={VAULT}` em todos os comandos (`{VAULT}` definido no `AGENTS.local.md`).

## Criar e Gerenciar Notas

> [!WARNING] Não use `create` para notas com frontmatter
> `obsidian.exe create "content=..."` **falha silenciosamente** — sai com código 0, sem
> mensagem de erro e sem criar o arquivo — quando o conteúdo contém aspas duplas. É o caso
> de todo frontmatter de ata (`"#atas"`, `issue: "[[...]]"`). O `obsidian.exe` é um binário
> Windows chamado do WSL e as aspas embutidas quebram o parsing da linha de comando.
>
> **Alternativa:** gravar o arquivo direto no disco do vault; o Obsidian detecta pelo
> filesystem watcher.
>
> ```bash
> cat > "Atas de Trabalho/2026/CLI-2026-03-02 - Manhã - Título.md" <<'EOF'
> ---
> tags:
>   - cliente-x
>   - "#atas"
> ---
> # Título da Ata
> EOF
> ```
>
> `read`, `open`, `files`, `search`, `move`, `delete` e `property:*` não passam `content=`
> e podem ser usados normalmente.

```bash
# Criar nova nota — só quando o conteúdo NÃO tem aspas duplas
obsidian.exe create "path=Atas de Trabalho/2026/CLI-2026-03-02 - Manhã - Título.md" \
  "content=---\ntags:\n  - cliente-x\n---\n# Trabalho Realizado" \
  "vault={VAULT}"

# Criar usando template
obsidian.exe create "path=Atas de Trabalho/2026/NomeDaNota.md" \
  "template=Trabalho Realizado - Conteúdo Nota" \
  "vault={VAULT}"

# Ler conteúdo
obsidian.exe read "path=Atas de Trabalho/2026/CLI-2026-03-02 - Manhã - Título.md" "vault={VAULT}"

# Adicionar ao final
obsidian.exe append "path=Atas de Trabalho/2026/NomeDaNota.md" \
  "content=\n## Nova Seção\nConteúdo aqui" \
  "vault={VAULT}"

# Adicionar no início
obsidian.exe prepend "path=NomeDaNota.md" "content=Texto no início\n" "vault={VAULT}"

# Abrir no Obsidian
obsidian.exe open "path=Atas de Trabalho/2026/NomeDaNota.md" "vault={VAULT}"

# Abrir em nova aba
obsidian.exe open "path=NomeDaNota.md" newtab "vault={VAULT}"

# Deletar nota
obsidian.exe delete "path=NomeDaNota.md" "vault={VAULT}"

# Mover/renomear
obsidian.exe move "path=NomeDaNota.md" "to=Atas de Trabalho/2026/" "vault={VAULT}"
obsidian.exe rename "path=NomeDaNota.md" "name=NovoNome.md" "vault={VAULT}"
```

## Listar Arquivos e Pastas

```bash
# Listar arquivos de uma pasta
obsidian.exe files "vault={VAULT}" "folder=Atas de Trabalho/2026" "ext=md"

# Listar todos os arquivos
obsidian.exe files "vault={VAULT}"

# Listar pastas
obsidian.exe folders "vault={VAULT}"
obsidian.exe folders "vault={VAULT}" "folder=Atas de Trabalho"

# Contar arquivos
obsidian.exe files "vault={VAULT}" "folder=Atas de Trabalho/2026" total

# Listar templates
obsidian.exe templates "vault={VAULT}"
```

## Busca

```bash
# Busca simples (retorna arquivos)
obsidian.exe search "query=kubernetes" "vault={VAULT}"

# Busca com contexto (retorna linhas)
obsidian.exe search:context "query=kubernetes helm" "vault={VAULT}" "limit=10"

# Busca em pasta específica
obsidian.exe search "query=Vault" "path=Atas de Trabalho" "vault={VAULT}"

# Busca case-sensitive
obsidian.exe search "query=Cliente" "vault={VAULT}" case

# Contar resultados
obsidian.exe search "query=reunião" "vault={VAULT}" total

# Busca e retorna JSON
obsidian.exe search "query=milestone" "vault={VAULT}" "format=json"
```

## Propriedades (Frontmatter)

```bash
# Ler uma propriedade
obsidian.exe property:read "name=data" "path=NomeDaNota.md" "vault={VAULT}"

# Definir propriedade
obsidian.exe property:set "name=duracao" "value=2h 30m" "path=NomeDaNota.md" "vault={VAULT}"
obsidian.exe property:set "name=data" "value=2026-03-02" "type=date" "path=NomeDaNota.md" "vault={VAULT}"

# Remover propriedade
obsidian.exe property:remove "name=campo" "path=NomeDaNota.md" "vault={VAULT}"

# Listar propriedades de um arquivo
obsidian.exe properties "path=NomeDaNota.md" "vault={VAULT}"

# Listar todas as propriedades do vault
obsidian.exe properties "vault={VAULT}" "format=json"
```

## Tags

```bash
# Listar todas as tags do vault
obsidian.exe tags "vault={VAULT}" counts sort=count

# Tags de um arquivo
obsidian.exe tags "path=NomeDaNota.md" "vault={VAULT}"

# Info de uma tag específica
obsidian.exe tag "name=atas" "vault={VAULT}" verbose
```

## Tarefas

```bash
# Listar tarefas pendentes
obsidian.exe tasks "vault={VAULT}" todo

# Listar tarefas concluídas
obsidian.exe tasks "vault={VAULT}" done

# Tarefas de um arquivo
obsidian.exe tasks "path=NomeDaNota.md" "vault={VAULT}" todo

# Tarefas com localização
obsidian.exe tasks "vault={VAULT}" todo verbose

# Marcar tarefa como concluída
obsidian.exe task "path=NomeDaNota.md" "line=15" done "vault={VAULT}"

# Toggle status da tarefa
obsidian.exe task "path=NomeDaNota.md" "line=15" toggle "vault={VAULT}"
```

## Daily Notes

```bash
# Abrir nota diária de hoje
obsidian.exe daily "vault={VAULT}"

# Ler nota diária
obsidian.exe daily:read "vault={VAULT}"

# Obter caminho da nota diária
obsidian.exe daily:path "vault={VAULT}"

# Adicionar ao final da nota diária
obsidian.exe daily:append "content=\n## Atualização\nTexto aqui" "vault={VAULT}"

# Adicionar ao início da nota diária
obsidian.exe daily:prepend "content=## Início do dia\n" "vault={VAULT}"
```

## Links e Backlinks

```bash
# Listar links de saída de uma nota
obsidian.exe links "path=NomeDaNota.md" "vault={VAULT}"

# Listar backlinks (quem aponta para a nota)
obsidian.exe backlinks "path=NomeDaNota.md" "vault={VAULT}" counts

# Notas sem links de saída
obsidian.exe deadends "vault={VAULT}"

# Notas sem links de entrada (órfãs)
obsidian.exe orphans "vault={VAULT}"

# Links não resolvidos
obsidian.exe unresolved "vault={VAULT}"
```

## Informações do Vault

```bash
# Info geral
obsidian.exe vault "vault={VAULT}"
obsidian.exe vault "vault={VAULT}" info=files

# Arquivos recentes
obsidian.exe recents "vault={VAULT}"

# Contagem de palavras
obsidian.exe wordcount "path=NomeDaNota.md" "vault={VAULT}"

# Estrutura de headings
obsidian.exe outline "path=NomeDaNota.md" "vault={VAULT}" "format=md"
```

## Templates

```bash
# Listar templates disponíveis
obsidian.exe templates "vault={VAULT}"

# Ler conteúdo de um template
obsidian.exe template:read "name=Trabalho Realizado - Conteúdo Nota" "vault={VAULT}"

# Ler template com variáveis resolvidas
obsidian.exe template:read "name=Trabalho Realizado - Título Nota" resolve "title=Meu Título" "vault={VAULT}"

# Inserir template na nota ativa
obsidian.exe template:insert "name=Metadados - Fragmento" "vault={VAULT}"
```

## Dicas

### Escape de caracteres especiais
```bash
# Usar \n para nova linha no content
obsidian.exe append "path=nota.md" "content=\n## Seção\nTexto" "vault={VAULT}"

# Usar \t para tab
obsidian.exe append "path=nota.md" "content=\t- Item com indent" "vault={VAULT}"

# Valores com espaços precisam de aspas
obsidian.exe open "path=Atas de Trabalho/2026/Minha Nota.md" "vault={VAULT}"
```

### Suprimir avisos do CLI
```bash
# Adicione ao final do comando para filtrar avisos
obsidian.exe files "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

### Filtrar saída
```bash
# Só arquivos markdown, sem attachments
obsidian.exe files "vault={VAULT}" "folder=Atas de Trabalho/2026" "ext=md" 2>&1 | grep -v attachments

# Atas de hoje
obsidian.exe files "vault={VAULT}" "folder=Atas de Trabalho/2026" "ext=md" 2>&1 | grep "CLI-2026-03-02"
```
