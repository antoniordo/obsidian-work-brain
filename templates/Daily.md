⬅️ [[<% moment().subtract(1, 'days').format('YYYY-MM-DD') %>]] | [[<% moment().add(1, 'days').format('YYYY-MM-DD') %>]] ➡️  
<% tp.date.now("dddd D [de] MMMM [de] YYYY") %>  
| <% await tp.system.suggester(["1 😴", "2 😪", "3 😐", "4 🙂", "5 ⚡"], ["🔋1/5😴", "🔋2/5😪", "🔋3/5😐", "🔋4/5🙂", "🔋5/5⚡"]) %> | 💼 <% tp.date.now("HH:mm") %> |
<hr  title="Separador Elegante" style="border:none; height:3px; background:linear-gradient(to right, #666, #ddd, #666);">

> [!EXAMPLE] 🎯 Foco de hoje
<%* const nl = String.fromCharCode(10); const foco = await tp.system.prompt("🎯 Foco de hoje (uma por linha)", "", false, true); if (foco && foco.trim()) { tR += foco.split(nl).filter(p => p.trim()).map(p => '> - [ ] ' + p.trim()).join(nl) + nl; } else { tR += '> - [ ] ' + nl; } -%>

> [!WARNING] TODOs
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
>       - file.name
>       - contexto
>     sort:
>       - property: prazo
>         direction: ASC
> ```

> [!TODO] 📥 Inbox — pendente de processamento
> ```base
> filters:
>   and:
>     - file.folder == "Inbox"
> views:
>   - type: table
>     name: Inbox
>     order:
>       - file.name
>     sort:
>       - property: file.ctime
>         direction: ASC
> ```

> [!ABSTRACT] 🌅 Manhã  — Processadas
> ```base
> filters:
>   and:
>     - file.hasTag("atas")
>     - file.folder == "Atas de Trabalho/2026"
>     - data == date("<% tp.date.now('YYYY-MM-DD') %>")
>     - periodo == "Manhã"
> views:
>   - type: table
>     name: Manhã
>     order:
>       - duracao
>       - file.name
>     sort:
>       - property: duracao
>         direction: ASC
> ```

> [!ABSTRACT] 🌤️ Tarde — Processadas
> ```base
> filters:
>   and:
>     - file.hasTag("atas")
>     - file.folder == "Atas de Trabalho/2026"
>     - data == date("<% tp.date.now('YYYY-MM-DD') %>")
>     - periodo == "Tarde"
> views:
>   - type: table
>     name: Tarde
>     order:
>       - duracao
>       - file.name
>     sort:
>       - property: duracao
>         direction: ASC
> ```

> [!NOTE]- 📅 Dia anterior
> ```base
> filters:
>   and:
>     - file.hasTag("atas")
>     - file.folder == "Atas de Trabalho/2026"
>     - data == date("<% moment().subtract(1, 'days').format('YYYY-MM-DD') %>")
> views:
>   - type: table
>     name: Ontem
>     order:
>       - periodo
>       - file.name
>     sort:
>       - property: periodo
>         direction: ASC
> ```

> [!ABSTRACT]- **Comentários extras do dia** (expanda para ver)
> - Nenhum