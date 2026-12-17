#!/usr/bin/env python3
"""
Faz upload de imagens referenciadas numa ata do Obsidian para o GitLab.

Uso: python3 gitlab_upload_images.py <ata_file> <vault_path> <gitlab_host> <project_id> <output_map_file>

O envio usa o login do `glab`: o script não lê nem recebe o token.

Saída: arquivo JSON com mapeamento { "filename.png": "![filename](url_gitlab)" }
       Imagens não encontradas ou que falharem no upload são omitidas do mapeamento.
"""

import sys
import re
import json
import mimetypes
import os
import subprocess
import tempfile
import unicodedata
import uuid

# ![[arquivo]] — o nome pode conter colchetes (ex.: "Slide - Ata [servidor-01].png");
# fecha no primeiro "]]" que não seja seguido de outro "]". Compartilhado com format_ata.py.
IMAGE_EMBED_RE = re.compile(r'!\[\[([^\n]+?)\]\](?!\])')


def find_image_refs(content: str) -> list[str]:
    return list(dict.fromkeys(IMAGE_EMBED_RE.findall(content)))


def ascii_filename(file_path: str) -> str:
    # Nome enviado ao GitLab só em ASCII: com o nome acentuado, o GitLab já gravou
    # "Reunião" como "ReuniÃ£o" na URL e no texto alternativo.
    name = unicodedata.normalize('NFKD', os.path.basename(file_path))
    name = name.encode('ascii', 'ignore').decode('ascii')
    return name.replace('"', '').replace(';', '_') or 'imagem.png'


def find_image_file(filename: str, vault_path: str) -> str | None:
    for root, _dirs, files in os.walk(vault_path):
        if filename in files:
            return os.path.join(root, filename)
    return None


def upload_image(file_path: str, gitlab_host: str, project_id: str) -> str | None:
    # O `glab api` não monta formulário: o corpo multipart vai pronto num arquivo temporário.
    boundary = uuid.uuid4().hex
    content_type = mimetypes.guess_type(file_path)[0] or 'application/octet-stream'
    head = (f'--{boundary}\r\n'
            f'Content-Disposition: form-data; name="file"; filename="{ascii_filename(file_path)}"\r\n'
            f'Content-Type: {content_type}\r\n\r\n').encode()
    with tempfile.TemporaryDirectory() as tmp:
        body_path = os.path.join(tmp, 'upload.bin')
        with open(file_path, 'rb') as image, open(body_path, 'wb') as body:
            body.write(head + image.read() + f'\r\n--{boundary}--\r\n'.encode())
        result = subprocess.run(
            ["glab", "api", "--hostname", gitlab_host, "--method", "POST",
             f"projects/{project_id}/uploads",
             "--header", f"Content-Type: multipart/form-data; boundary={boundary}",
             "--input", body_path],
            capture_output=True, text=True, encoding='utf-8'
        )
    if result.returncode != 0:
        return None
    try:
        data = json.loads(result.stdout)
        return data.get("markdown")
    except json.JSONDecodeError:
        return None


def main() -> None:
    # No Windows a saída redirecionada é cp1252, que não tem ✓ ✗ ⚠ →.
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    if len(sys.argv) != 6:
        print(
            "Uso: gitlab_upload_images.py <ata_file> <vault_path> <gitlab_host> <project_id> <output_map>",
            file=sys.stderr
        )
        sys.exit(1)

    ata_file, vault_path, gitlab_host, project_id, output_map = sys.argv[1:]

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
        markdown_link = upload_image(file_path, gitlab_host, project_id)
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
