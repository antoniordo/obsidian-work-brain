---
name: atas-relatorio-horas
description: 'Use esta skill quando o usuário quiser gerar um relatório de horas por pessoa a partir das atas de uma data. Acione quando disser "relatório de horas", "gerar relatório de horas", "horas das pessoas", "comandos spend", "horas por participante", ou qualquer variação que implique extrair as horas trabalhadas das atas do vault e montar os comandos /spend do GitLab.'
---

# Gerar Relatório de Horas a partir das Atas

Gera um relatório de horas por pessoa, lendo as atas do vault de uma data,
e produz os comandos `/spend` do GitLab para cada participante.

---

## 1. Coletar parâmetros

### Data
- Argumento da skill pode conter a data (`YYYY-MM-DD` ou `DD/MM/YYYY`) ou um período.
- Se nenhuma data for informada, usar **hoje** (data do sistema).

### Pessoas
- O relatório é sempre por pessoa(s) específica(s).
- **Se nenhuma pessoa for informada, PERGUNTAR antes de prosseguir** — não gerar para todos por padrão.
- Aceitar uma ou mais pessoas. Cada pessoa é identificada pelo wikilink da nota em
  `Recursos/Pessoas/` (ex.: `[[Beltrano da Silva|Beltrano]]`).

> Colaboradores frequentes (oferecer como sugestão quando o usuário não especificar):
> ver a seção "Colaboradores frequentes" do `AGENTS.local.md`.

---

## 2. Localizar as atas da data

```bash
obsidian.exe search "query=data: {YYYY-MM-DD}" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

Considerar apenas notas em `Atas de Trabalho/`. Ignorar notas cujo nome comece com `!`
(restritas — não ler o corpo).

---

## 3. Ler cada ata e aplicar os filtros

Para cada ata da data, ler o conteúdo:

```bash
obsidian.exe read "path=Atas de Trabalho/{ANO}/{NOME}.md" "vault={VAULT}" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

Extrair do frontmatter e do corpo:
- `data`, `periodo`, `duracao`
- `issue` (wikilink da issue)
- **Participantes** — lista sob `## Dados gerais` → `- **Participantes:**`

**Filtros obrigatórios:**
- **Ignorar atas sem a propriedade `issue`** — só entram no relatório atas que tenham `issue`.
- Para cada pessoa solicitada, incluir a ata apenas se ela constar como participante.
  - Casar pelo nome da nota (parte antes do `|` no wikilink). Ex.: a pessoa
    `[[Beltrano da Silva|Beltrano]]` casa com o participante
    `[[Beltrano da Silva|...]]` independentemente do alias exibido.

---

## 4. Resolver o link da issue

Para cada ata, obter a URL da issue a partir da nota referenciada em `issue`
(`Recursos/issues-gitlab/{Nome da Issue}.md`). Construir a URL a partir do frontmatter:

```
https://{GITLAB_HOST}/{repositorio_issue}/-/issues/{numero_issue}
```

Se preferir, usar diretamente a linha do bloco `## Link` da nota de issue.

---

## 5. Montar o relatório (markdown)

Uma seção por pessoa, na ordem em que foram solicitadas. Dentro de cada seção, uma
linha por ata (ordenada por data/período).

**Formato:**

```markdown
**Pessoa - [[<Nome da nota da pessoa>|<Alias>]]**

| Data       | Nota                  | Link da issue        | Horas      | Comando Spend                              |
| ---------- | --------------------- | -------------------- | ---------- | ------------------------------------------ |
| DD/MM/YYYY | [[Backlink da ata]]   | {URL da issue}       | {duracao}  | /spend {duracao} {YYYY-MM-DD}              |
```

Regras das colunas:
- **Data** — formato `DD/MM/YYYY` (ex.: `08/06/2026`).
- **Nota** — backlink Obsidian da ata: `[[Nome da ata sem extensão]]`.
- **Link da issue** — URL completa resolvida no passo 4.
- **Horas** — valor exato da propriedade `duracao` (ex.: `2h`, `1h 30m`).
- **Comando Spend** — `/spend <duracao> <data YYYY-MM-DD>` (ex.: `/spend 2h 2026-06-08`).

Se uma pessoa solicitada não participou de nenhuma ata elegível na data, indicar
explicitamente: `_Nenhuma ata elegível encontrada nesta data._`

---

## 6. Entregar

Exibir o relatório em markdown diretamente na conversa. Não publicar nada no GitLab —
os comandos `/spend` são apenas gerados para o usuário usar quando quiser.
