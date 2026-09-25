---
usuario_principal: "[[Fulano de Tal|Fulano]]"
clientes:
  - nome: Cliente X
    prefixo: CLI
    tag: cliente-x
  - nome: Empresa X
    prefixo: EMP
    tag: empresa-x
gitlab_host: gitlab.example.com
gitlab_repo_padrao: grupo/projeto
daily_prefixo: CLI
daily_tag: cliente-x
daily_issue: "[[Issue 1234 - Alinhamentos da equipe]]"
daily_equipe:
  - "[[Beltrano da Silva|Beltrano]]"
  - "[[Ciclano Souza]]"
---
# Configuração do Vault

> Copie esta nota para `Configuração do Vault.md` (local, fora do git) e troque os valores
> fictícios pelos seus.

Dados lidos pelos templates do Templater e pelo script `atas-publicar`. Os mesmos valores,
para o Claude, estão em `AGENTS.local.md`.

- `usuario_principal` — você; entra como primeiro participante das atas.
- `clientes` — opções do template `Trabalho Realizado` (prefixo e tag de cada contexto). O
  primeiro da lista nomeia a seção de cliente do template `Pessoa`.
- `gitlab_host` / `gitlab_repo_padrao` — usados nos templates `Issue` e no `publicar_ata.py`.
- `daily_*` — prefixo, tag, issue e equipe (além de você) do template `Reunião Diária`.
