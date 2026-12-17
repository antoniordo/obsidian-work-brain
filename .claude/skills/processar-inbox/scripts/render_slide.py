#!/usr/bin/env python3
"""
Renderiza o HTML do slide de resumo da ata em PNG (1920×1080), com Edge ou Chrome headless.

Uso: python render_slide.py <slide.html> <saida.png>

- Substitui {{CSS}} no HTML pelo conteúdo de ../assets/slide.css (o HTML fica autocontido).
- Usa um perfil temporário do navegador e um timeout: o Edge às vezes não encerra sozinho.
- Sai com código 1 se o PNG não for gerado.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CSS = SKILL_DIR / 'assets' / 'slide.css'
TIMEOUT = 60

CANDIDATOS = [
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    'msedge', 'microsoft-edge', 'google-chrome', 'chromium', 'chromium-browser',
]


def achar_navegador() -> str:
    for c in CANDIDATOS:
        if os.path.isabs(c) and os.path.exists(c):
            return c
        achado = shutil.which(c)
        if achado:
            return achado
    sys.exit('Erro: nenhum Edge/Chrome encontrado para renderizar o slide.')


def esperar_png(saida: Path) -> bool:
    # No Windows o executável do Edge devolve o controle antes de gravar o PNG:
    # esperar o arquivo aparecer e o tamanho parar de mudar.
    anterior = -1
    for _ in range(TIMEOUT * 2):
        if saida.exists():
            tamanho = saida.stat().st_size
            if tamanho > 0 and tamanho == anterior:
                return True
            anterior = tamanho
        time.sleep(0.5)
    return saida.exists() and saida.stat().st_size > 0


def encerrar(proc: subprocess.Popen, perfil: Path) -> None:
    # Encerra só os processos do navegador abertos com o perfil temporário deste slide.
    if proc.poll() is None:
        proc.kill()
    if os.name == 'nt':
        filtro = str(perfil).replace("'", "''")
        subprocess.run(['powershell', '-NoProfile', '-Command',
                        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "
                        f"'*{filtro}*' }} | ForEach-Object {{ Stop-Process -Id $_.ProcessId -Force "
                        "-ErrorAction SilentlyContinue }"], capture_output=True)
    else:
        subprocess.run(['pkill', '-f', str(perfil)], capture_output=True)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit('Uso: python render_slide.py <slide.html> <saida.png>')
    origem, saida = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()

    html = origem.read_text(encoding='utf-8').replace('{{CSS}}', CSS.read_text(encoding='utf-8'))
    saida.parent.mkdir(parents=True, exist_ok=True)
    if saida.exists():
        saida.unlink()

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        pagina = Path(tmp) / 'slide.html'
        pagina.write_text(html, encoding='utf-8')
        perfil = Path(tmp) / 'perfil'
        proc = subprocess.Popen([
            achar_navegador(), '--headless=new', '--disable-gpu', '--hide-scrollbars',
            '--default-background-color=00000000', '--window-size=1920,1080',
            f'--user-data-dir={perfil}', f'--screenshot={saida}', pagina.as_uri(),
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        gerado = esperar_png(saida)
        encerrar(proc, perfil)

    if not gerado:
        sys.exit(f'Erro: o PNG não foi gerado ({saida}).')
    print(f'Slide gerado: {saida}')


if __name__ == '__main__':
    main()
