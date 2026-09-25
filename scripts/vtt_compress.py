#!/usr/bin/env python3
# vtt_compress.py
#
# Pré-processa arquivos VTT removendo IDs de cue e simplificando o formato
# para reduzir consumo de tokens ao enviar transcrições para LLMs.
#
# USO:
#   python vtt_compress.py <arquivo.vtt>
#
# SAÍDA:
#   Texto comprimido no formato: [HH:MM:SS] Speaker: texto
#   Redirecionável para arquivo: python vtt_compress.py reuniao.vtt > saida.txt
#
# EXEMPLO DE USO PARA IA:
#   1. Execute este script no arquivo VTT fornecido
#   2. Use a saída como transcrição para gerar a ata de reunião

import re
import sys

def simplify_vtt(vtt_text):
    # Remove header e separa em blocos por linha em branco
    vtt_text = re.sub(r'^WEBVTT.*?\n', '', vtt_text.strip())
    blocks = re.split(r'\n\s*\n', vtt_text)
    
    result = []
    for block in blocks:
        lines = block.strip().splitlines()
        if not lines:
            continue
        
        # Remove cue ID (linha com UUID)
        if re.match(r'^[a-f0-9\-]+/\d+-\d+$', lines[0]):
            lines = lines[1:]
        
        if not lines:
            continue
        
        # Extrai timestamp
        timestamp = ''
        if '-->' in lines[0]:
            timestamp = '[' + lines[0].split('-->')[0].strip()[:8] + ']'
            lines = lines[1:]
        
        # Junta linhas restantes e extrai speaker/texto
        text = ' '.join(lines).strip()
        match = re.match(r'<v (.+?)>(.*?)</v>', text, re.DOTALL)
        if match:
            speaker = match.group(1).strip()
            content = ' '.join(match.group(2).split())  # normaliza espaços/quebras
            result.append(f"{timestamp} {speaker}: {content}")
        elif text:
            result.append(f"{timestamp} {text}")
    
    return '\n'.join(result)

if __name__ == "__main__":
    input_file = sys.argv[1]
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    print(simplify_vtt(content))