<%-* moment.locale("pt-br"); -%>
---
tags:
  - "#atas"
  - ano<%tp.date.now("YYYY")%>
  - <% moment().format("MMMM") %>
  - <%tp.date.now("MMM")%>/<%tp.date.now("YYYY")%>
data: <%tp.date.now("YYYY-MM-DD")%>
periodo: <%* const periodo = await tp.system.suggester(["Manhã", "Tarde"], ["Manhã", "Tarde"]) %><% periodo %>
duracao: 
relacionados:
---
