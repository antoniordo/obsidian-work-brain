# gitlab-assist

Skill para interagir com o GitLab usando o CLI [`glab`](https://gitlab.com/gitlab-org/cli#installation).

Quando instalada, o Claude identifica automaticamente pedidos relacionados ao GitLab e executa as ações corretas — sem necessidade de comandos manuais.

---

## Pré-requisitos

- [`glab`](https://gitlab.com/gitlab-org/cli#installation) instalado e autenticado (`glab auth login`)
- Python 3 (`python3` ou `python`) disponível no PATH

---

## O que a skill faz

| Ação | Exemplo de pedido |
|---|---|
| Criar issue | "Cria uma issue no projeto X com título Y" |
| Criar issue com template | "Abre um chamado usando o template de bug" |
| Listar issues | "Lista as issues abertas do projeto X" |
| Ver detalhes de uma issue | "Mostra a issue #42 do projeto X" |
| Fechar issue | "Fecha a issue #42" |
| Reabrir issue | "Reabre a issue #15" |
| Atribuir issue | "Atribui a issue #10 para mim" |
| Comentar em issue | "Adiciona um comentário na issue #7" |

A skill também é acionada quando você menciona `glab`, `gitlab cli`, ou pede para "abrir um chamado no gitlab".

---

## Scripts auxiliares

Localizados em `scripts/`:

| Script | Descrição |
|---|---|
| `encode_project.py` | Converte `OWNER/REPO` para o formato `OWNER%2FREPO` usado na API |
| `get_template.py` | Lista ou busca o conteúdo de templates de issue de um projeto |

---

## Compatibilidade

Funciona em Windows, macOS e Linux. Os comandos `glab` são nativos em todas as plataformas; os scripts auxiliares requerem Python 3.
