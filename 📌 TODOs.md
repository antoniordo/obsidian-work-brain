---
tags:
  - todo
data_criacao: 2026-06-30
---
# 📌 TODOs

> [!TODO] 📥 A fazer
> ```base
> filters:
>   and:
>     - file.hasTag("todo")
>     - file.folder == "TODOs"
>     - status == "aberta"
>     - prioridade == "normal"
> views:
>   - type: table
>     name: A fazer
>     order:
>       - prazo
>       - contexto
>       - file.name
>     sort:
>       - property: prazo
>         direction: ASC
> ```

> [!NOTE] 💤 Baixa prioridade
> ```base
> filters:
>   and:
>     - file.hasTag("todo")
>     - file.folder == "TODOs"
>     - status == "aberta"
>     - prioridade == "baixa"
> views:
>   - type: table
>     name: Baixa prioridade
>     order:
>       - prazo
>       - contexto
>       - file.name
>     sort:
>       - property: prazo
>         direction: ASC
> ```

> [!SUCCESS]- ✅ Concluído
> ```base
> filters:
>   and:
>     - file.hasTag("todo")
>     - file.folder == "TODOs"
>     - status == "concluida"
> views:
>   - type: table
>     name: Concluído
>     order:
>       - file.name
>     sort:
>       - property: file.mtime
>         direction: DESC
> ```
