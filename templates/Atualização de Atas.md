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

const novoTitulo = `GER-${dataAtual} - ${periodo} - Atualizando atas`;
await tp.file.rename(novoTitulo);
-%>
<%"---"%>
tags:
  - "#atas"
  - "#atas_das_atas"
  - ano<% dataMoment.format("YYYY") %>
  - <% dataMoment.format("MMMM") %>
  - <% dataMoment.format("MMM") %>/<% dataMoment.format("YYYY") %>
data: <% dataAtual %>
periodo: <% periodo %>
duracao: 1h
relacionados:
<%"---"%>
# Atualização de atas de trabalho

## Dados gerais
- **Data:**  <% dataMoment.format("DD/MM/YYYY") %>  
- **Período:** <% periodo %>
- **Participantes:**
	- <% cfg.usuario_principal %>

## Descrição
- Revisão de atas rascunho
- Coleta de artefatos complementares
- Processamento com processar-inbox
- Publicação de atas
- Geração de relatório para colaboradores participantes

