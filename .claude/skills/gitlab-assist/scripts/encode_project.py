#!/usr/bin/env python3
# Uso: python encode_project.py "meu-grupo/meu-projeto"
# Saída: meu-grupo%2Fmeu-projeto
import sys
print(sys.argv[1].replace("/", "%2F"))
