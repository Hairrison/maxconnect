"""Inicia o MaxConnect:  python run.py [--config config.yaml] [--host 0.0.0.0] [--port 8650]

Também é o ponto de entrada do executável (MaxConnect.exe, gerado pelo PyInstaller).
"""
import argparse
import logging
import os
import shutil
import sys
import threading
import webbrowser
from pathlib import Path

FROZEN = getattr(sys, "frozen", False)


def _prepare_frozen() -> None:
    """No executável, dados e config ficam ao lado do .exe (não na pasta temporária do PyInstaller)."""
    base = Path(sys.executable).resolve().parent
    os.chdir(base)
    cfg = base / "config.yaml"
    example = Path(getattr(sys, "_MEIPASS", base)) / "config.example.yaml"
    if not cfg.exists() and example.exists():
        shutil.copyfile(example, cfg)
        print(f"  config.yaml criado em {cfg} (edite para ajustar o seu plano e os alertas)")


def main() -> None:
    ap = argparse.ArgumentParser(description="MaxConnect — monitoramento de link, segurança e infraestrutura")
    ap.add_argument("--config", default=None, help="caminho do config.yaml")
    ap.add_argument("--host", default=None)
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--debug", action="store_true")
    ap.add_argument("--no-browser", action="store_true", help="não abrir o navegador ao iniciar")
    args = ap.parse_args()

    if FROZEN:
        _prepare_frozen()

    import uvicorn

    from maxconnect.api import create_app
    from maxconnect.config import load_config

    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO,
                        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s", stream=sys.stdout)
    cfg = load_config(args.config)
    host = args.host or cfg["server"]["host"]
    port = args.port or cfg["server"]["port"]
    app = create_app(cfg)
    url = f"http://{'localhost' if host in ('0.0.0.0', '127.0.0.1') else host}:{port}"
    print(f"\n  MaxConnect rodando em {url}")
    if FROZEN:
        print(f"  Dados em {Path(cfg['data_dir']).resolve()}  ·  feche esta janela ou Ctrl+C para parar")
    print()
    if FROZEN and not args.no_browser:
        threading.Timer(2.0, webbrowser.open, args=(url,)).start()
    uvicorn.run(app, host=host, port=port, log_level="warning")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception:
        if not FROZEN:
            raise
        # no .exe a janela fecharia na hora; mantém o erro visível
        import traceback
        traceback.print_exc()
        input("\nErro ao iniciar o MaxConnect. Pressione Enter para sair...")
        sys.exit(1)
