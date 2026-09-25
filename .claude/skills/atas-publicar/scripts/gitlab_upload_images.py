#!/usr/bin/env python3
"""
Faz upload de imagens referenciadas numa ata do Obsidian para o GitLab.

Uso: python3 gitlab_upload_images.py <ata_file> <vault_path> <gitlab_url> <project_id> <token> <output_map_file>

Saída: arquivo JSON com mapeamento { "filename.png": "![filename](url_gitlab)" }
       Imagens não encontradas ou que falharem no upload são omitidas do mapeamento.
"""

import sys
import re
import json
import os
import subprocess


def find_image_refs(content: str) -> list[str]:
    return list(dict.fromkeys(re.findall(r'!\[\[([^\]]+)\]\]', content)))


def find_image_file(filename: str, vault_path: str) -> str | None:
    for root, _dirs, files in os.walk(vault_path):
        if filename in files:
            return os.path.join(root, filename)
    return None


def upload_image(file_path: str, gitlab_url: str, project_id: str, token: str) -> str | None:
    url = f"{gitlab_url}/api/v4/projects/{project_id}/uploads"
    result = subprocess.run(
        ["curl", "--silent", "--request", "POST",
         "--header", f"PRIVATE-TOKEN: {token}",
         "--form", f"file=@{file_path}",
         url],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        return None
    try:
        data = json.loads(result.stdout)
        return data.get("markdown")
    except json.JSONDecodeError:
        return None


def main() -> None:
    if len(sys.argv) != 7:
        print(
            "Uso: gitlab_upload_images.py <ata_file> <vault_path> <gitlab_url> <project_id> <token> <output_map>",
            file=sys.stderr
        )
        sys.exit(1)

    ata_file, vault_path, gitlab_url, project_id, token, output_map = sys.argv[1:]

    with open(ata_file, 'r', encoding='utf-8') as f:
        content = f.read()

    image_refs = find_image_refs(content)
    if not image_refs:
        print("Nenhuma imagem encontrada na ata.")
        with open(output_map, 'w', encoding='utf-8') as f:
            json.dump({}, f)
        return

    print(f"{len(image_refs)} imagem(ns) encontrada(s): {', '.join(image_refs)}")

    mapping: dict[str, str] = {}
    for ref in image_refs:
        file_path = find_image_file(ref, vault_path)
        if not file_path:
            print(f"  ⚠ Não encontrada no vault: {ref}", file=sys.stderr)
            continue
        markdown_link = upload_image(file_path, gitlab_url, project_id, token)
        if markdown_link:
            mapping[ref] = markdown_link
            print(f"  ✓ Upload OK: {ref} → {markdown_link}")
        else:
            print(f"  ✗ Falha no upload: {ref}", file=sys.stderr)

    with open(output_map, 'w', encoding='utf-8') as f:
        json.dump(mapping, f, ensure_ascii=False, indent=2)

    print(f"Mapeamento salvo em {output_map} ({len(mapping)}/{len(image_refs)} imagens enviadas).")


if __name__ == '__main__':
    main()
