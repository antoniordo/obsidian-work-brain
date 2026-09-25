#!/usr/bin/env python3
# Uso: python get_template.py "meu-grupo/meu-projeto" "nome-do-template"
# Saída: conteúdo textual do template
import sys, json, subprocess

project = sys.argv[1].replace("/", "%2F")
template = sys.argv[2]

result = subprocess.run(
    ["glab", "api", f"projects/{project}/templates/issues/{template}"],
    capture_output=True, text=True
)

if result.returncode != 0:
    print(f"Erro ao buscar template: {result.stderr}", file=sys.stderr)
    sys.exit(1)

data = json.loads(result.stdout)
print(data["content"])
