<%-*
moment.locale("pt-br");
const cfgArquivo = tp.file.find_tfile("Configuração do Vault");
if (!cfgArquivo) { new Notice("Nota 'Configuração do Vault' não encontrada — crie a partir de 'Configuração do Vault.example'"); return; }
const cfg = app.metadataCache.getFileCache(cfgArquivo).frontmatter;
const dataAtual = await tp.system.prompt("Data", tp.date.now("YYYY-MM-DD"));
const dataMoment = moment(dataAtual, "YYYY-MM-DD");
const hora = parseInt(tp.date.now("H"));
const periodoSugerido = hora < 12 ? "Manhã" : "Tarde";
const periodo = await tp.system.prompt("Período", periodoSugerido);

const novoTitulo = `${cfg.daily_prefixo}-${dataAtual} - ${periodo} - Reunião Diária`;
await tp.file.rename(novoTitulo);
-%>
<%"---"%>
tags:
  - "#atas"
  - "#reunioes"
  - ano<% dataMoment.format("YYYY") %>
  - <% dataMoment.format("MMMM") %>
  - <% dataMoment.format("MMM") %>/<% dataMoment.format("YYYY") %>
  - <% cfg.daily_tag %>
data: <% dataAtual %>
periodo: <% periodo %>
duracao: 1h
issue: "<% cfg.daily_issue %>"
<%"---"%>
# Reunião diária

## Dados gerais
- **Data:**  <% dataMoment.format("DD/MM/YYYY") %>  
- **Período:** <% periodo %>
- **Participantes:**
	- <% cfg.usuario_principal %><%* tR += cfg.daily_equipe.map(p => `\n\t- ${p}`).join("") %>

## Descrição
Cada participante apresentou o que foi realizado desde a última reunião diária e o que pretende fazer a seguir
