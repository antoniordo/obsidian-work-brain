<%-*
const cfgArquivo = tp.file.find_tfile("Configuração do Vault");
if (!cfgArquivo) { new Notice("Nota 'Configuração do Vault' não encontrada — crie a partir de 'Configuração do Vault.example'"); return; }
const cfg = app.metadataCache.getFileCache(cfgArquivo).frontmatter;
const numeroIssue = await tp.system.prompt("Número da issue");
const tituloIssue = await tp.system.prompt("Título da issue");

if (!/^\d+$/.test(numeroIssue ?? "")) {
  new Notice("O número da issue deve conter apenas dígitos");
  return;
}

const novoTitulo = `Issue ${numeroIssue} - ${tituloIssue}`;
await tp.file.rename(novoTitulo);
-%>
<%"---"%>
plataforma_issue: gitlab
numero_issue: <% numeroIssue %>
repositorio_issue: <% cfg.gitlab_repo_padrao %>
relacionados:
<%"---"%>
## Link
https://<% cfg.gitlab_host %>/<% cfg.gitlab_repo_padrao %>/-/issues/<% numeroIssue %>

## Texto docs
```
<% tituloIssue %> #<% numeroIssue %>
```

