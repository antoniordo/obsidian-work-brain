<%-*
moment.locale("pt-br");
const cfgArquivo = tp.file.find_tfile("Configuração do Vault");
if (!cfgArquivo) { new Notice("Nota 'Configuração do Vault' não encontrada — crie a partir de 'Configuração do Vault.example'"); return; }
const cfg = app.metadataCache.getFileCache(cfgArquivo).frontmatter;
const cliente = await tp.system.suggester(cfg.clientes.map(c => c.nome), cfg.clientes);
const prefixo = cliente.prefixo;
const dataAtual = await tp.system.prompt("Data", tp.date.now("YYYY-MM-DD"));
const dataMoment = moment(dataAtual, "YYYY-MM-DD");
const hora = parseInt(tp.date.now("H"));
const periodoSugerido = hora < 12 ? "Manhã" : "Tarde";
const periodo = await tp.system.prompt("Período", periodoSugerido);
const descricao = await tp.system.prompt("Descrição do relato");

const novoTitulo = `${prefixo}-${dataAtual} - ${periodo} - ${descricao}`;
await tp.file.rename(novoTitulo);

const tagPrincipal = cliente.tag;
-%>
<%"---"%>
tags:
  - <% tagPrincipal %>
  - "#atas"
  - ano<% dataMoment.format("YYYY") %>
  - <% dataMoment.format("MMMM") %>
  - <% dataMoment.format("MMM") %>/<% dataMoment.format("YYYY") %>
data: <% dataAtual %>
periodo: <% periodo %>
duracao: 
issue: 
relacionados: 
<%"---"%>
# Trabalho Realizado
## Dados gerais
- **Data:**  <% dataMoment.format("DD/MM/YYYY") %>  
- **Período:** <% periodo %>
- **Participantes:**
	- <% cfg.usuario_principal %>

## Resumo executivo
- <%* tR += "#todo" %>
## Descrição
- <%* tR += "#todo" %>

## Próximos passos
- <%* tR += "#todo" %>

## Estimativa de conclusão
<%* tR += "#todo" %> dia(s)
