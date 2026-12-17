#!/usr/bin/env python3
"""
Publica uma ata do Obsidian como comentário numa issue do GitLab.

Uso:
  python3 publicar_ata.py <caminho_ata> [--dry-run] [--force] [--no-registrar-horas]

Argumentos:
  caminho_ata           Caminho relativo da ata dentro do vault, ex:
                        "Atas de Trabalho/2026/CLI-2026-06-01 - Manhã - Título.md"

Flags:
  --dry-run             Lê metadados e imprime resumo sem publicar nada
  --force               Republica mesmo se link_nota já estiver preenchido
  --no-registrar-horas  Não envia /spend após publicar

Pré-requisitos:
  - obsidian.exe acessível no PATH (ou via WSL)
  - nota "Configuração do Vault.md" na raiz do vault, com gitlab_host
  - glab autenticado (glab auth status)
  - python3 com pyyaml (ou fallback regex)
"""

import sys
import os
import re
import json
import subprocess
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
VAULT_PATH = str(SCRIPT_DIR.parents[3])  # <vault>/.claude/skills/atas-publicar/scripts
VAULT = Path(VAULT_PATH).name              # o Obsidian nomeia o vault pela pasta
GITLAB_HOST = ""                           # lido de "Configuração do Vault.md" em main()
CLI_NOISE = ["Loading updated", "installer is out", "download"]
PUBLICADOR = "script publicar_ata.py"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def run_obsidian(*args: str) -> str:
    result = subprocess.run(
        ["obsidian.exe"] + list(args),
        capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    lines = [l for l in result.stdout.splitlines() if not any(n in l for n in CLI_NOISE)]
    return "\n".join(lines).strip()


def obsidian_read(path: str) -> str:
    return run_obsidian("read", f"path={path}", f"vault={VAULT}")


def obsidian_search(query: str, folder: str = "", limit: int = 5) -> str:
    args = ["search", f"query={query}", f"vault={VAULT}", f"limit={limit}"]
    if folder:
        args.append(f"path={folder}")
    return run_obsidian(*args)


def parse_frontmatter(content: str) -> dict:
    stripped = content.lstrip("\n")
    if not stripped.startswith("---"):
        return {}
    end = stripped.find("\n---", 3)
    if end == -1:
        return {}
    block = stripped[3:end].strip()
    try:
        import yaml
        return yaml.safe_load(block) or {}
    except ImportError:
        pass
    # Fallback: parse key: value pairs
    result = {}
    for line in block.splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            result[key.strip()] = val.strip().strip('"').strip("'")
    return result


def read_gitlab_host() -> str:
    """gitlab_host da nota local 'Configuração do Vault.md' (fora do git)."""
    config = Path(VAULT_PATH) / "Configuração do Vault.md"
    if not config.exists():
        abort(f"Nota de configuração não encontrada: {config}")
    host = str(parse_frontmatter(config.read_text(encoding="utf-8")).get("gitlab_host") or "")
    if not host:
        abort(f"Campo 'gitlab_host' ausente em {config}")
    return host


def extract_issue_title(issue_field: str) -> str:
    """'[[Issue 1234 - Título]]' → 'Issue 1234 - Título'"""
    return re.sub(r'^\[\[(.+)\]\]$', r'\1', issue_field.strip().strip('"'))


def get_project_id(repo: str) -> str:
    encoded = repo.replace("/", "%2F")
    result = subprocess.run(
        ["glab", "api", f"projects/{encoded}"],
        capture_output=True, text=True
    )
    try:
        return str(json.loads(result.stdout)["id"])
    except (json.JSONDecodeError, KeyError):
        abort(f"Não foi possível obter o ID do projeto para '{repo}'")


def abort(msg: str) -> None:
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(1)


# ---------------------------------------------------------------------------
# Leitura de metadados
# ---------------------------------------------------------------------------

def read_ata_meta(ata_path: str) -> tuple[str, dict]:
    """Retorna (conteúdo_raw, frontmatter)."""
    content = obsidian_read(ata_path)
    if not content:
        abort(f"Não foi possível ler a ata: {ata_path}")
    return content, parse_frontmatter(content)


def read_issue_meta(issue_title: str, ano: str) -> dict:
    """Lê a nota de issue e retorna seu frontmatter."""
    # Tenta caminhos diretos conhecidos para notas de issue
    candidates = [
        f"Recursos/issues-gitlab/{issue_title}.md",
        f"Atas de Trabalho/{ano}/{issue_title}.md",
    ]
    content = ""
    for path in candidates:
        content = obsidian_read(path)
        if content:
            break
    if not content:
        # Fallback: busca no vault
        results = obsidian_search(issue_title, limit=3)
        if not results:
            abort(f"Nota de issue não encontrada: '{issue_title}'. Informe numero_issue e repositorio_issue manualmente.")
        # Usa a primeira linha de resultado como caminho
        first_line = results.splitlines()[0].strip()
        content = obsidian_read(first_line)
        if not content:
            abort(f"Não foi possível ler a nota de issue: {issue_title}")
    return parse_frontmatter(content)


# ---------------------------------------------------------------------------
# Upload de imagens
# ---------------------------------------------------------------------------

def upload_images(ata_raw_path: str, repo: str) -> str:
    """Faz upload das imagens e retorna o caminho do JSON de mapeamento (ou '' se sem imagens)."""
    with open(ata_raw_path, "r", encoding="utf-8") as f:
        content = f.read()
    if not re.search(r'!\[\[', content):
        return ""
    image_map_path = tempfile.mktemp(suffix=".json", prefix="image_map_")
    project_id = get_project_id(repo)
    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT_DIR / "gitlab_upload_images.py"),
            ata_raw_path,
            VAULT_PATH,
            GITLAB_HOST,
            project_id,
            image_map_path,
        ],
        capture_output=False,
        text=True,
    )
    if result.returncode != 0:
        print("Aviso: falha no upload de imagens; usando placeholder.", file=sys.stderr)
        return ""
    return image_map_path


# ---------------------------------------------------------------------------
# Publicação
# ---------------------------------------------------------------------------

def publish_note(numero: str, repo: str, note_path: str) -> str:
    """Publica o comentário e retorna a URL do note."""
    note_content = Path(note_path).read_text(encoding="utf-8")
    if len(note_content) > 30000:
        # Linha de comando do Windows tem limite (~32k caracteres): envia o
        # corpo por arquivo, direto pela API de notas.
        from urllib.parse import quote
        endpoint = f"projects/{quote(repo, safe='')}/issues/{numero}/notes"
        result = subprocess.run(
            ["glab", "api", "--hostname", GITLAB_HOST, "--method", "POST",
             endpoint, "--field", f"body=@{note_path}"],
            capture_output=True, text=True, encoding="utf-8"
        )
        if result.returncode != 0:
            abort(f"Falha ao publicar: {result.stderr.strip() or result.stdout.strip()}")
        try:
            note_id = json.loads(result.stdout)["id"]
        except (ValueError, KeyError):
            abort(f"Comentário possivelmente publicado, mas resposta inesperada:\n{result.stdout}")
        return f"https://{GITLAB_HOST}/{repo}/-/issues/{numero}#note_{note_id}"
    result = subprocess.run(
        ["glab", "issue", "note", numero, "--repo", repo, "--message", note_content],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        abort(f"Falha ao publicar: {result.stderr.strip()}")
    # Extrai URL do stdout
    match = re.search(r'https://\S+#note_\S+', result.stdout)
    if not match:
        abort(f"Comentário publicado mas URL não encontrada no output:\n{result.stdout}")
    return match.group(0)


def register_spend(numero: str, repo: str, duracao: str, data: str) -> None:
    env = os.environ.copy()
    env["MSYS_NO_PATHCONV"] = "1"
    subprocess.run(
        ["glab", "issue", "note", numero, "--repo", repo, "--message", f"/spend {duracao} {data}"],
        capture_output=True, text=True, env=env
    )


def update_frontmatter_link(ata_path: str, url: str) -> None:
    """Grava link_nota no frontmatter editando o arquivo diretamente.

    O subcomando 'property:set' do CLI do Obsidian faz round-trip com o app e
    não funciona pela interop WSL→Windows (retorna erro sem gravar). Por isso
    editamos o arquivo direto no VAULT_PATH, que é acessível e confiável.
    """
    full_path = os.path.join(VAULT_PATH, ata_path)
    with open(full_path, encoding="utf-8") as f:
        content = f.read()

    new_line = f'link_nota: "{url}"'
    if re.search(r'^link_nota:.*$', content, flags=re.MULTILINE):
        # Substitui a linha existente (vazia ou preenchida)
        content = re.sub(r'^link_nota:.*$', lambda m: new_line, content,
                         count=1, flags=re.MULTILINE)
    else:
        # Insere antes do campo 'data:' (convenção do projeto)
        content = re.sub(r'^(data:.*)$', lambda m: new_line + "\n" + m.group(0),
                         content, count=1, flags=re.MULTILINE)

    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)


# ---------------------------------------------------------------------------
# Modo dry-run
# ---------------------------------------------------------------------------

def dry_run(ata_path: str) -> None:
    ata_name = Path(ata_path).name
    ano = re.search(r'\d{4}', ata_name)
    ano = ano.group(0) if ano else "2026"

    print("Lendo ata...", file=sys.stderr)
    content, fm = read_ata_meta(ata_path)
    issue_field = str(fm.get("issue") or "")
    if not issue_field:
        abort("Campo 'issue' ausente no frontmatter da ata.")
    issue_title = extract_issue_title(issue_field)

    print("Lendo nota de issue...", file=sys.stderr)
    issue_fm = read_issue_meta(issue_title, ano)

    numero = str(issue_fm.get("numero_issue") or "")
    repo = str(issue_fm.get("repositorio_issue") or "")
    plataforma = str(issue_fm.get("plataforma_issue") or "gitlab")
    link_atual = str(fm.get("link_nota") or "")
    ja_publicada = "sim — " + link_atual if link_atual else "não"

    print()
    print(f"ATA:          {ata_name}")
    print(f"ISSUE:        {issue_title} (#{numero})")
    print(f"REPO:         {repo}")
    print(f"PLATAFORMA:   {plataforma}")
    print(f"DATA:         {fm.get('data', '?')} | DURAÇÃO: {fm.get('duracao', '?')}")
    print(f"JÁ PUBLICADA: {ja_publicada}")


# ---------------------------------------------------------------------------
# Fluxo principal
# ---------------------------------------------------------------------------

def main() -> None:
    global GITLAB_HOST
    # No Windows a saída redirecionada é cp1252, que não tem o "→" do format_ata.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)

    dry = "--dry-run" in args
    force = "--force" in args
    no_horas = "--no-registrar-horas" in args
    ata_path = next((a for a in args if not a.startswith("--")), None)

    if not ata_path:
        abort("Informe o caminho da ata como primeiro argumento.")

    ata_name = Path(ata_path).name

    # Guard: nota protegida
    if ata_name.startswith("!"):
        abort(f"A nota '{ata_name}' é restrita e não pode ser publicada no GitLab.")

    GITLAB_HOST = read_gitlab_host()

    if dry:
        dry_run(ata_path)
        return

    ano = re.search(r'\d{4}', ata_name)
    ano = ano.group(0) if ano else "2026"

    # 1. Ler ata
    print("Lendo ata...")
    content, fm = read_ata_meta(ata_path)

    # 2. Guards
    link_atual = str(fm.get("link_nota") or "")
    if link_atual and not force:
        abort(f"Ata já publicada: {link_atual}\nUse --force para republicar.")

    issue_field = str(fm.get("issue") or "")
    if not issue_field:
        abort("Campo 'issue' ausente no frontmatter. Informe manualmente.")
    issue_title = extract_issue_title(issue_field)
    duracao = str(fm.get("duracao") or "")
    data = str(fm.get("data") or "")

    # 3. Ler issue
    print("Lendo nota de issue...")
    issue_fm = read_issue_meta(issue_title, ano)
    numero = str(issue_fm.get("numero_issue") or "")
    repo = str(issue_fm.get("repositorio_issue") or "")
    plataforma = str(issue_fm.get("plataforma_issue") or "gitlab")

    if not numero or not repo:
        abort("Campos numero_issue/repositorio_issue não encontrados na nota de issue.")
    if plataforma != "gitlab":
        abort(f"Plataforma '{plataforma}' não suportada. Apenas 'gitlab'.")

    # 4. Salvar ata raw
    ata_raw = tempfile.mktemp(suffix=".md", prefix="ata_raw_")
    Path(ata_raw).write_text(content, encoding="utf-8")

    # 5. Upload de imagens (se houver)
    print("Verificando imagens...")
    image_map_path = upload_images(ata_raw, repo)

    # 6. Formatar
    print("Formatando ata...")
    note_path = tempfile.mktemp(suffix=".md", prefix="gitlab_note_")
    sys.path.insert(0, str(SCRIPT_DIR))
    from format_ata import format_ata
    format_ata(ata_raw, note_path, ata_name, PUBLICADOR, image_map_path)

    # 7. Publicar
    print(f"Publicando na issue #{numero} em {repo}...")
    url = publish_note(numero, repo, note_path)
    print(f"Publicado: {url}")

    # 8. Atualizar frontmatter
    print("Atualizando link_nota na ata...")
    update_frontmatter_link(ata_path, url)

    # 9. Registrar horas
    if not no_horas and duracao and data:
        print(f"Registrando {duracao} em {data}...")
        register_spend(numero, repo, duracao, data)
        horas_status = f"{duracao} em {data}"
    else:
        horas_status = "não registrado"

    # 10. Resumo
    print()
    print("Ata publicada com sucesso!")
    print(f"  Issue:             #{numero} em {repo}")
    print(f"  Comentário:        {url}")
    print(f"  Horas registradas: {horas_status}")
    print(f"  link_nota:         atualizado na ata")


if __name__ == "__main__":
    main()
