---
name: atas-publicar
description: 'Use esta skill quando o usuário quiser publicar uma ata de trabalho como comentário em uma issue do GitLab. Acione quando o usuário disser "publicar ata", "postar ata no gitlab", "registrar ata na issue", "comentar ata", ou qualquer variação que implique enviar o conteúdo de uma ata do Obsidian para uma issue GitLab.'
---

# Publicar Ata no GitLab

Wrapper sobre `scripts/publicar_ata.py`. A IA só atua em dois momentos: resolver o caminho da ata (se não informado) e validar semanticamente se a ata bate com a issue antes de publicar.

---

## 1. Verificar pré-requisitos

```bash
glab auth status 2>&1 | head -5
```

Se não autenticado, oriente o usuário e pare.

---

## 2. Identificar a ata

> ⛔ Se o nome da ata começar com `!`, encerrar imediatamente:
> `"A nota [[!Nome]] é restrita ao Obsidian e não pode ser publicada no GitLab."`

**Com argumento `$ARGUMENTS`:** buscar por nome ou data:

```bash
obsidian.exe search "query=$ARGUMENTS" "path=Atas de Trabalho" "vault={VAULT}" "limit=5" 2>&1 | grep -v "Loading updated\|installer is out\|download"
```

**Sem argumento:** listar as atas mais recentes para o usuário escolher:

```bash
obsidian.exe files "vault={VAULT}" "folder=Atas de Trabalho/$(date +%Y)" "ext=md" 2>&1 | grep -v "Loading updated\|installer is out\|download" | tail -10
```

Confirmar com o usuário qual ata usar e obter o caminho completo relativo, ex:
`Atas de Trabalho/2026/CLI-2026-06-01 - Manhã - Título.md`

---

## 3. Dry-run — obter metadados para validação

```bash
python3 .claude/skills/atas-publicar/scripts/publicar_ata.py "{CAMINHO_ATA}" --dry-run 2>&1 | grep -v "^Lendo"
```

O script imprime um resumo como:
```
ATA:          CLI-2026-06-01 - Manhã - Título da Ata.md
ISSUE:        Issue 1234 - Exemplo de issue (#1234)
REPO:         grupo/projeto
PLATAFORMA:   gitlab
DATA:         2026-06-01 | DURAÇÃO: 2h
JÁ PUBLICADA: não
```

**Se `JÁ PUBLICADA: sim`:** exibir o link atual e perguntar ao usuário se deseja republicar. Só prosseguir com `--force` se o usuário confirmar.

---

## 4. Validação semântica (único passo com raciocínio de IA)

Com o resumo do dry-run em mãos, verificar se ata e issue são semanticamente coerentes:

- Os termos do título da ata têm correspondência razoável com o título da issue?
- O conteúdo parece ser sobre o mesmo escopo?

**Se houver inconsistência:**
```
⚠️ Atenção — possível issue incorreta

Ata:   {TITULO_ATA}
Issue: {TITULO_ISSUE} (#{NUMERO_ISSUE})

Motivo: {EXPLICAÇÃO OBJETIVA}

Deseja prosseguir mesmo assim? (sim/não)
```
Aguardar confirmação. Se não, encerrar sem nenhuma alteração.

**Se estiver coerente:** prosseguir sem comentário — não adicionar ruído ao fluxo.

---

## 5. Publicar

```bash
python3 .claude/skills/atas-publicar/scripts/publicar_ata.py "{CAMINHO_ATA}"
```

Flags opcionais:
- `--force` — se o usuário confirmou republicação (ata já tinha `link_publicacao`)
- `--no-registrar-horas` — se o usuário não quer registrar horas

O script executa tudo: formata a ata, faz upload de imagens (se houver), publica o comentário, atualiza o frontmatter com `link_publicacao` e registra as horas com `/spend`.

---

## 6. Confirmação final

O próprio script exibe o resumo ao final. Encerrar sem oferecer ações adicionais.

---

## Casos de erro

| Situação | Ação |
|---|---|
| Ata começa com `!` | Recusar imediatamente (tratado pelo script e pela skill) |
| Campo `issue` ausente | Script aborta — pedir `numero_issue` e `repositorio_issue` manualmente e usar outra abordagem |
| Nota da issue não encontrada | Script aborta — idem |
| `plataforma_issue ≠ gitlab` | Script aborta com mensagem clara |
| Ata já tem `link_publicacao` | Script aborta — confirmar com usuário antes de passar `--force` |
| `glab issue note` falha | Script aborta sem atualizar o frontmatter |
