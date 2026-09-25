---
name: importar-issue-gitlab
description: >
  Crie uma nova nota de issue do GitLab no vault Obsidian. Use esta skill quando o
  usuário quiser importar uma issue do GitLab para o Obsidian, criar a nota de uma issue,
  registrar uma issue no vault, ou quando disser "nova nota de issue", "importar issue",
  "criar nota da issue", "trazer issue para o Obsidian" ou citar um número de issue com
  intenção de criar/abrir a nota correspondente.
---

# Importar Issue GitLab

Cria a nota de referência de uma issue do GitLab no vault.

**Pasta de destino:** `Recursos/issues-gitlab/`
**Repositório padrão:** `{GITLAB_REPO_PADRAO}` (ver `AGENTS.local.md`)

---

## 1. Coletar parâmetros

Se o número da issue não foi informado, pergunte:

> Qual é o número da issue?

Se o repositório não foi informado, usar o padrão: `{GITLAB_REPO_PADRAO}`.

---

## 2. Buscar dados da issue via API

Use o endpoint da API do GitLab via `glab api` para obter título e descrição:

```bash
ENCODED_REPO=$(python3 -c "import sys; print('{REPO}'.replace('/', '%2F'))")
glab api "projects/${ENCODED_REPO}/issues/{ID}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

Substitua o repo pelo informado pelo usuário se diferente do padrão. O retorno é JSON com os campos:
- `iid` — número da issue
- `title` — título
- `description` — corpo/descrição (pode ser null)
- `web_url` — URL completa

Se `glab api` não estiver disponível ou falhar, use como fallback:

```bash
glab issue view {ID} --repo {REPO} 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

E extraia manualmente o título da linha `title:` e o corpo do restante da saída.

---

## 3. Verificar se a nota já existe

```bash
obsidian.exe search "query=numero_issue: {ID}" "path=Recursos/issues-gitlab" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

Se retornar algum arquivo, avise o usuário:

> A nota da issue #{ID} já existe: `{caminho}`. Deseja sobrescrever ou apenas abrir a nota?

Se optar por abrir, vá direto para o passo 5. Se optar por sobrescrever, prossiga normalmente.

---

## 4. Criar a nota

### Construir o conteúdo

Use um script Python inline para montar o frontmatter e o corpo, lendo o JSON da API:

```python
import subprocess, json, sys

repo = "{REPO}"
issue_id = {ID}
encoded = repo.replace("/", "%2F")

result = subprocess.run(
    ["glab", "api", f"projects/{encoded}/issues/{issue_id}"],
    capture_output=True, text=True
)
data = json.loads(result.stdout)

titulo = data["title"]
descricao = data.get("description") or ""
web_url = data["web_url"]
numero = data["iid"]
repositorio = repo

titulo_seguro = titulo.replace("/", "-")
nome_nota = f"Issue {numero} - {titulo_seguro}"
caminho = f"Recursos/issues-gitlab/{nome_nota}.md"

frontmatter = f"""---
plataforma_issue: gitlab
numero_issue: {numero}
repositorio_issue: {repositorio}
relacionados:
---"""

corpo = f"""## Link
{web_url}

## Texto docs
```
{titulo} #{numero}
```

## Descrição
{descricao}"""

conteudo = frontmatter + "\n" + corpo

print(f"NOME_NOTA={nome_nota}")
print(f"CAMINHO={caminho}")
print("---CONTEUDO---")
print(conteudo)
```

Execute o script, extraia `NOME_NOTA`, `CAMINHO` e o conteúdo após `---CONTEUDO---`.

### Criar no Obsidian

```bash
obsidian.exe create "path={CAMINHO}" "content={CONTEUDO}" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

> **Atenção com caracteres especiais:** ao passar `content=` via linha de comando, use aspas duplas no shell e escape barras invertidas e aspas no conteúdo se necessário. Em alternativa, grave o conteúdo em arquivo temporário e leia com cat, ou use uma abordagem de múltiplas linhas via here-doc quando estiver em bash.

---

## 5. Abrir no Obsidian

```bash
obsidian.exe open "path={CAMINHO}" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

---

## 6. Confirmar ao usuário

Informe:

> Nota criada: `{NOME_NOTA}`
> Caminho: `Recursos/issues-gitlab/{NOME_NOTA}.md`

---

## Exemplo de nota gerada

Para a issue #1234 "Exemplo de issue" do repositório `grupo/projeto`:

```markdown
---
plataforma_issue: gitlab
numero_issue: 1234
repositorio_issue: grupo/projeto
relacionados:
---
## Link
https://gitlab.example.com/grupo/projeto/-/issues/1234

## Texto docs
```
Exemplo de issue #1234
```

## Descrição
{corpo da issue conforme GitLab}
```
