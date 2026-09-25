---
name: gitlab-assist
description: 'Use esta skill sempre que o usuário quiser interagir com o GitLab via linha de comando: criar issue, criar cartão, abrir tarefa, registrar bug, listar issues, ver detalhes de issue, fechar ou reabrir issue, atribuir issue, fazer comentário em issue, listar templates de issue, ou qualquer outra operação com issues no GitLab. Acione também quando o usuário mencionar "glab", "gitlab cli", ou pedir para "abrir um chamado no gitlab".'
---

# GitLab Tools

Skill para interagir com o GitLab usando o CLI `glab`.

> **Compatibilidade:** os comandos `glab` funcionam em Windows, macOS e Linux. Os scripts
> auxiliares requerem Python 3 (`python3` ou `python`).

---

## 1. Verificar pré-requisitos

Antes de qualquer ação, verifique se o ambiente está pronto.

### glab instalado?

```
glab --version
```

Se o comando falhar, informe o usuário:

> O `glab` (GitLab CLI) não foi encontrado. Instale em:
> https://gitlab.com/gitlab-org/cli#installation
>
> Após instalar, execute `glab auth login` para autenticar.

Não prossiga sem o `glab` disponível.

### Usuário autenticado?

```
glab auth status
```

Se indicar que não está autenticado, oriente:

> Execute `glab auth login` e siga as instruções para informar o host e o token de acesso.

Não prossiga sem autenticação confirmada.

---

## 2. Identificar o projeto

Todo comando precisa de um projeto alvo no formato `OWNER/REPO` ou `GRUPO/SUBGRUPO/REPO`.

**Detecção automática:** se o usuário estiver dentro de um repositório git com remote do GitLab configurado, o `glab` detecta o projeto automaticamente (sem `--repo`).

**Informado pelo usuário:** use `--repo OWNER/REPO` em todos os comandos.

Se o projeto não for claro, pergunte antes de executar:

> Qual é o projeto GitLab? (ex: `meu-grupo/meu-projeto` ou `grupo/subgrupo/projeto`)

---

## 3. Criar issue

### Sem template

```
glab issue create --repo OWNER/REPO --title "Título da issue" --description "Descrição detalhada"
```

### Com template

**Passo 1 — Listar templates disponíveis:**

```
python scripts/get_template.py OWNER/REPO
```

Se o script não estiver acessível, use diretamente:

```
glab api "projects/OWNER%2FREPO/templates/issues"
```

O retorno é uma lista JSON com `name` de cada template. Exiba os nomes para o usuário escolher.

**Passo 2 — Buscar o conteúdo do template escolhido:**

```
python scripts/get_template.py OWNER/REPO NOME_DO_TEMPLATE
```

O script retorna o conteúdo textual do template pronto para uso.

**Passo 3 — Preencher e criar:**

Se o template contiver placeholders como `[DESCRIÇÃO]`, mostre ao usuário e peça preenchimento antes de criar. Em seguida:

```
glab issue create --repo OWNER/REPO --title "Título" --description "conteúdo preenchido"
```

---

## 4. Listar issues

```
glab issue list --repo OWNER/REPO
```

Filtros disponíveis — pergunte ao usuário se quiser refinar:

| Flag | Descrição |
|---|---|
| `--state opened` | Apenas abertas (padrão) |
| `--state closed` | Apenas fechadas |
| `--state all` | Todas |
| `--assignee @me` | Atribuídas a mim |
| `--assignee USERNAME` | Atribuídas a outro usuário |
| `--label "nome"` | Filtrar por label |
| `--search "texto"` | Buscar no título |

Exemplo com filtros:

```
glab issue list --repo OWNER/REPO --state opened --assignee @me
```

---

## 5. Ver detalhes de uma issue

```
glab issue view ID --repo OWNER/REPO
```

Exibe título, descrição, labels, assignee, status e comentários. Se o usuário não informar o ID, sugira listar primeiro (`glab issue list`).

---

## 6. Fechar ou reabrir issue

```
glab issue close ID --repo OWNER/REPO
```

```
glab issue reopen ID --repo OWNER/REPO
```

Se o usuário não informar o ID nem a ação desejada, pergunte antes de executar.

---

## 7. Atribuir issue

```
glab issue update ID --repo OWNER/REPO --assignee USERNAME
```

Para atribuir ao próprio usuário logado:

```
glab issue update ID --repo OWNER/REPO --assignee @me
```

Se o usuário não informar o assignee, pergunte se quer atribuir a si mesmo ou a outro usuário.

---

## 8. Comentar em uma issue

```
glab issue note ID --repo OWNER/REPO --message "Texto do comentário"
```

Se o usuário não informar o número da issue, pergunte antes de executar.

---

## Scripts auxiliares

Localizados em `scripts/` dentro desta skill:

| Script | Uso | Descrição |
|---|---|---|
| `encode_project.py` | `python scripts/encode_project.py OWNER/REPO` | Converte `/` em `%2F` para uso na API |
| `get_template.py` | `python scripts/get_template.py OWNER/REPO NOME` | Busca o conteúdo de um template de issue |

Use `python3` se `python` não estiver disponível no ambiente.

---

## Resumo dos comandos

| Ação | Comando |
|---|---|
| Verificar instalação | `glab --version` |
| Verificar autenticação | `glab auth status` |
| Criar issue | `glab issue create --repo OWNER/REPO --title "título" --description "descrição"` |
| Listar templates | `python scripts/get_template.py OWNER/REPO` |
| Buscar template | `python scripts/get_template.py OWNER/REPO NOME` |
| Listar issues | `glab issue list --repo OWNER/REPO` |
| Ver detalhes | `glab issue view ID --repo OWNER/REPO` |
| Fechar issue | `glab issue close ID --repo OWNER/REPO` |
| Reabrir issue | `glab issue reopen ID --repo OWNER/REPO` |
| Atribuir issue | `glab issue update ID --repo OWNER/REPO --assignee USERNAME` |
| Comentar | `glab issue note ID --repo OWNER/REPO --message "comentário"` |
