# Instruções para a IA de atas
<%*
const cfgArquivo = tp.file.find_tfile("Configuração do Vault");
if (!cfgArquivo) { new Notice("Nota 'Configuração do Vault' não encontrada — crie a partir de 'Configuração do Vault.example'"); return; }
const cfg = app.metadataCache.getFileCache(cfgArquivo).frontmatter;
const hora = parseInt(tp.date.now("H"))
let periodo
if (hora < 12) {
  periodo = "Manhã"
} else if (hora < 18) {
  periodo = "Tarde"
} else {
  periodo = "Noite"
}

const titulo = await tp.system.prompt("Título da ata")
await tp.file.rename(`ATA - ${tp.date.now("YYYY-MM-DD-HHmmss")} - ${periodo} - ${titulo}`)

// Instruções: revisão sempre; estrutura (escolha única); extras (escolha múltipla até "Concluir"/Esc)
const instrucoes = ["- Revisar texto e gramática — corrigir ortografia, acentuação e concordância sem mudar o sentido"]

const estruturas = [
  "- Estruture — organizar as anotações em seções `##` por tópico, sem acrescentar conteúdo",
  "- Estruture e elabore — além de estruturar, transformar anotações curtas em texto corrido, usando só fatos da fonte",
  "- Estruture e elabore (seja verboso) — além de estruturar, transformar anotações curtas em texto corrido e detalhado, explicando contexto e motivos, usando só fatos da fonte",
]
const estrutura = await tp.system.suggester(["Estruture", "Estruture e elabore", "Estruture e elabore (seja verboso)", "Nenhum"], [...estruturas, null], false, "Estrutura da ata")
if (estrutura) instrucoes.push(estrutura)

let extras = [
  ["Revise trabalhos anteriores na issue", "- Revise trabalhos anteriores na issue — ler as atas anteriores da mesma issue para checar a coerência e atualizar os próximos passos (marcar os concluídos, manter os pendentes)"],
  ["Complemente com transcrição (.vtt)", "vtt"],
  ["Use o glab para consultar MR/commits/issue", "glab"],
  ["Ignore próximos passos e estimativa de conclusão", "- Ignore próximos passos e estimativa de conclusão"],
]
while (extras.length > 0) {
  const escolha = await tp.system.suggester(["✔ Concluir", ...extras.map(e => e[0])], [null, ...extras], false, "Instruções extras (Esc ou Concluir para terminar)")
  if (!escolha) break
  extras = extras.filter(e => e !== escolha)
  if (escolha[1] === "vtt") {
    const arquivo = await tp.system.prompt("Arquivo da transcrição") || "<arquivo.vtt>"
    instrucoes.push(`- Complemente com a transcrição em \`${arquivo}\` — minhas anotações são o roteiro, a transcrição traz os detalhes`)
  } else if (escolha[1] === "glab") {
    const alvo = await tp.system.prompt("MR/commits/issue a consultar") || "<MR/commits/issue>"
    instrucoes.push(`- Use o glab para consultar ${alvo} e adicionar contexto`)
  } else {
    instrucoes.push(escolha[1])
  }
}
tR += instrucoes.join("\n")
%>
<hr  title="Separador Elegante marcando fim da atividade" style="border:none; height:3px; background:linear-gradient(to right, #666, #ddd, #666);">
# Dados gerais
- **Data:**  <%tp.date.now("DD/MM/YYYY")%> 
- **Período:** <% periodo %>  
- **Participantes:**
	- <% cfg.usuario_principal %><%*
// Escolha múltipla de pessoas em Recursos/Pessoas (busca também pelos aliases, ex: @usuário) até "Concluir"/Esc
let pessoas = app.vault.getMarkdownFiles()
  .filter(f => f.path.startsWith("Recursos/Pessoas/") && f.basename !== cfg.usuario_principal.replace(/^\[\[([^|\]]+).*$/, "$1"))
  .sort((a, b) => a.basename.localeCompare(b.basename))
const rotulo = f => {
  const aliases = [].concat(app.metadataCache.getFileCache(f)?.frontmatter?.aliases ?? [])
  return aliases.length ? `${f.basename} (${aliases.join(", ")})` : f.basename
}
const participantes = []
while (true) {
  const pessoa = await tp.system.suggester(["✔ Concluir", "✎ Digitar nome (sem nota no vault)", ...pessoas.map(rotulo)], [null, "digitar", ...pessoas], false, `Participantes além de você (${participantes.length} escolhidos — Esc ou Concluir para terminar)`)
  if (!pessoa) break
  if (pessoa === "digitar") {
    const nome = await tp.system.prompt("Nome do participante")
    if (nome) participantes.push(nome)
  } else {
    participantes.push(`[[${pessoa.basename}]]`)
    pessoas = pessoas.filter(f => f !== pessoa)
  }
}
tR += participantes.map(p => `\n\t- ${p}`).join("")
%>
## Propriedades
issue: <%*
// Notas de issue do vault, da mais recente (maior número) para a mais antiga; Esc ou "sem issue" → #todo
const issues = app.vault.getMarkdownFiles()
  .filter(f => /^Issue \d+ - /.test(f.basename))
  .sort((a, b) => parseInt(b.basename.slice(6)) - parseInt(a.basename.slice(6)))
const issue = await tp.system.suggester(["(sem issue — #todo)", ...issues.map(f => f.basename)], [null, ...issues], false, "Issue da ata")
tR += issue ? `[[${issue.basename}]]` : "#" + "todo"
%>
relacionados: <%*
// Escolha múltipla entre as notas do vault (recém-modificadas primeiro) até "Concluir"/Esc; nenhuma → #todo
let notas = app.vault.getMarkdownFiles()
  .filter(f => !f.path.startsWith("templates/") && !f.path.startsWith("Arquivo/"))
  .sort((a, b) => b.stat.mtime - a.stat.mtime)
const relacionados = []
while (true) {
  const nota = await tp.system.suggester(["✔ Concluir", ...notas.map(f => f.basename)], [null, ...notas], false, `Relacionados (${relacionados.length} escolhidos — Esc ou Concluir para terminar)`)
  if (!nota) break
  relacionados.push(`[[${nota.basename}]]`)
  notas = notas.filter(f => f !== nota)
}
tR += relacionados.length ? relacionados.join(", ") : "#" + "todo"
%>
duracao: <%* tR += "#" + "todo"; %>

<hr  title="Separador Elegante marcando fim da atividade" style="border:none; height:3px; background:linear-gradient(to right, #666, #ddd, #666);">

# <% tp.file.cursor() %>Descrição

# Próximos passos
- <%* tR += "#" + "todo"; %>

# Estimativa de conclusão
<%* tR += "#" + "todo"; %>


<hr  title="Separador Elegante marcando fim da atividade" style="border:none; height:3px; background:linear-gradient(to right, #666, #ddd, #666);">