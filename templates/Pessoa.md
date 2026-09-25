<%-*
const nomeCompleto = await tp.system.prompt("Nome completo da pessoa");
await tp.file.rename(nomeCompleto);
-%>
<%"---"%>
tags:
  - pessoa
aliases:
  - 
<%"---"%>
# Informação pessoal
**Nome completo:** <% nomeCompleto %>
**Email:** TODO
**Empresa:** 

## Comentários
