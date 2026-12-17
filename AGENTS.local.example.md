# Configuração local do vault (não versionada)

> Copie este arquivo para `AGENTS.local.md` e troque os valores fictícios pelos seus.
> O `AGENTS.local.md` é carregado automaticamente pelo Claude Code e fica fora do git.

Valores dos marcadores usados no `AGENTS.md` e nas skills. Os templates do Templater leem os
mesmos dados da nota `Configuração do Vault.md`; ao mudar algo aqui, mude lá também.

## Marcadores

| Marcador | Valor |
|---|---|
| `{VAULT}` | `MeuVault` |
| `{VAULT_PATH}` | `C:\Users\fulano\Documents\Obsidian\MeuVault` |
| `{EMPRESA}` | `Empresa X` |
| `{USUARIO_PRINCIPAL}` | `[[Fulano de Tal\|Fulano]]` (nota `Fulano de Tal`, alias de exibição `Fulano`) |
| `{GITLAB_HOST}` | `gitlab.example.com` |
| `{GITLAB_REPO_PADRAO}` | `grupo/projeto` |

## Prefixos das atas

| Prefixo | Contexto                                                      | Tag de identificação   |
| ------- | ------------------------------------------------------------- | ---------------------- |
| `CLI`   | Trabalho no cliente **Cliente X**                             | `cliente-x`            |
| `GER`   | Trabalho **geral/operacional** (redigir atas, reunião diária) | *(sem tag de cliente)* |
| `EMP`   | Notas internas **Empresa X** (não pertence a cliente)         | `empresa-x`            |

**Exemplos:**
- `CLI-2026-03-02 - Manhã - Encerramento Milestone Fevereiro 2026.md`
- `GER-2026-03-02 - Manhã - Atualizando atas.md`
- `EMP-2026-01-30 - Manhã - Reunião com gestor de carreira.md`

O frontmatter `CLI` segue o modelo "cliente" do `AGENTS.md` (com `issue` e `link_nota`); o `EMP`
segue o modelo "empresa".

## Pastas específicas deste vault

| Pasta | Uso |
|---|---|
| `Recursos/Empresa X/` | Recursos internos da empresa (treinamentos, entrevistas) |

## Tipos de nota adicionais (processar-inbox)

| Tipo | Sinais | Destino |
|---|---|---|
| *(nenhum)* | | |

## Colaboradores frequentes (atas-relatorio-horas)

`[[Beltrano da Silva|Beltrano]]`, `[[Ciclano Souza]]`.

## Tenants do Teams (teams-assist)

| Tenant | Como reconhecer (organização no menu da conta) | Endereço | Pasta de transcrições |
|---|---|---|---|
| `empresa-x` | Empresa X | `https://teams.microsoft.com` | `Recursos/Empresa X/Transcrições` |
| `cliente-x` | Cliente X | `https://teams.microsoft.com` | `Recursos/Cliente X/Transcrições` |
| *(geral)* | escopo não determinado | — | `Recursos/Transcrições` |
