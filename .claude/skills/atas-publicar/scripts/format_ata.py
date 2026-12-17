#!/usr/bin/env python3
"""
Formata uma ata do Obsidian para publicação no GitLab.

Uso: python3 format_ata.py <input_file> <output_file> [nome_da_ata] [publicador] [image_map_file]

Transformações aplicadas:
1. Remove frontmatter (bloco --- ... ---)
2. Insere bloco <!--obsidian ... --> com metadados (se nome_da_ata fornecido)
3. ![[imagem]] → link GitLab (se image_map_file fornecido) ou _(imagem disponível na ata do Obsidian)_
4. [[@alias]]  → @alias
5. [[Título|Alias]] → Alias
6. [[Título]]  → Título
0. [[Ata publicada]] (link_nota preenchido) → [texto](url do GitLab), antes das demais
"""

import sys
import re
import json
from pathlib import Path


def remove_frontmatter(content: str) -> str:
    stripped = content.lstrip('\n')
    if not stripped.startswith('---'):
        return content
    end = stripped.find('\n---', 3)
    if end == -1:
        return content
    return stripped[end + 4:].lstrip('\n')


def remove_internal_callouts(content: str) -> str:
    # Callouts "> [!NOTE] Interno <empresa>" são reservados ao vault e não vão para o GitLab.
    # O bloco vai do cabeçalho até a última linha consecutiva iniciada por ">".
    out, skipping = [], False
    for line in content.split('\n'):
        if re.match(r'^>\s*\[!note\][-+]?\s*interno\b', line, re.IGNORECASE):
            skipping = True
            continue
        if skipping and line.startswith('>'):
            continue
        skipping = False
        out.append(line)
    return '\n'.join(out)


def published_link(target: str) -> str:
    # link_nota da ata citada em Atas de Trabalho/ (relativo à raiz do vault), ou ''
    for path in Path('Atas de Trabalho').glob(f'**/{target}.md'):
        m = re.search(r'^link_nota:\s*"?([^"\n]*)"?\s*$', path.read_text(encoding='utf-8'), re.MULTILINE)
        if m and m.group(1).strip():
            return m.group(1).strip()
    return ''


def link_published_notes(content: str) -> str:
    # [[Ata publicada#Seção|Alias]] → [Alias](url do comentário no GitLab)
    def replace(m: re.Match) -> str:
        target, anchor, alias = m.group(1), m.group(2), m.group(3)
        url = published_link(target)
        if not url:
            return m.group(0)
        return f'[{alias or target}]({url})'

    return re.sub(r'(?<!!)\[\[([^\]|#]+)(?:#([^\]|]+))?(?:\|([^\]]+))?\]\]', replace, content)


def convert_wikilinks(content: str, image_map: dict[str, str]) -> str:
    content = link_published_notes(content)
    # Imagens: ![[filename]] → link GitLab se disponível, senão placeholder
    def replace_image(m: re.Match) -> str:
        ref = m.group(1)
        return image_map.get(ref, '_(imagem disponível na ata do Obsidian)_')

    # Mesmo padrão do gitlab_upload_images.py: aceita colchetes no nome do arquivo
    content = re.sub(r'!\[\[([^\n]+?)\]\](?!\])', replace_image, content)
    # Menções: [[@alias]] → @alias
    content = re.sub(r'\[\[@([^\]|]+)\]\]', r'@\1', content)
    # Wikilinks com alias: [[Título|Alias]] → Alias
    content = re.sub(r'\[\[([^\]|]+)\|([^\]]+)\]\]', r'\2', content)
    # Wikilinks simples: [[Título]] → Título
    content = re.sub(r'\[\[([^\]]+)\]\]', r'\1', content)
    return content


def build_header_comment(nota_name: str, publicador: str = '') -> str:
    name = nota_name.removesuffix('.md')
    lines = ['<!--obsidian', f'ata: {name}']
    if publicador:
        lines.append(f'publicador: {publicador}')
    lines.append('-->')
    return '\n'.join(lines) + '\n'


def load_image_map(image_map_path: str) -> dict[str, str]:
    try:
        with open(image_map_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def format_ata(
    input_path: str,
    output_path: str,
    nota_name: str = '',
    publicador: str = '',
    image_map_path: str = '',
) -> None:
    image_map = load_image_map(image_map_path) if image_map_path else {}
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    content = remove_frontmatter(content)
    content = remove_internal_callouts(content)
    content = convert_wikilinks(content, image_map)
    content = content.rstrip('\n') + '\n'
    if nota_name:
        content = build_header_comment(nota_name, publicador) + content
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Formatado: {input_path} → {output_path}")


if __name__ == '__main__':
    # No Windows a saída redirecionada é cp1252, que não tem o "→".
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    if len(sys.argv) not in (3, 4, 5, 6):
        print(
            "Uso: python3 format_ata.py <input_file> <output_file> [nome_da_ata] [publicador] [image_map_file]",
            file=sys.stderr
        )
        sys.exit(1)
    nota_name = sys.argv[3] if len(sys.argv) >= 4 else ''
    publicador = sys.argv[4] if len(sys.argv) >= 5 else ''
    image_map_path = sys.argv[5] if len(sys.argv) == 6 else ''
    try:
        format_ata(sys.argv[1], sys.argv[2], nota_name, publicador, image_map_path)
    except FileNotFoundError as e:
        print(f"Erro: arquivo não encontrado — {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Erro inesperado: {e}", file=sys.stderr)
        sys.exit(1)
