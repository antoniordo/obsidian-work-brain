<%*
const texto = await tp.system.prompt("📝 TODO — texto da tarefa");
if (!texto) { return; }
const prioridade = await tp.system.suggester(["Normal", "Baixa prioridade"], ["normal", "baixa"], false, "Prioridade");
const prazo = await tp.system.prompt("📅 Prazo (YYYY-MM-DD) — opcional", "", false);
const contexto = await tp.system.prompt("🏷️ Contexto — opcional", "", false);
await tp.file.move("TODOs/" + texto.replace(/[\\/:*?\"<>|]/g, "-"));
-%>
---
tags: [todo]
status: aberta
prioridade: <% prioridade %>
prazo: <% prazo %>
contexto: <% contexto %>
---
