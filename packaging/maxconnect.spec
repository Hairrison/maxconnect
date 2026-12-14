# -*- mode: python ; coding: utf-8 -*-
# Gera o executável do MaxConnect.   pyinstaller --noconfirm packaging/maxconnect.spec
# Saída: dist/MaxConnect.exe (Windows) ou dist/MaxConnect (Linux/macOS), arquivo único.
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

ROOT = Path(SPECPATH).parent
IS_WIN = sys.platform == "win32"

hidden = (
    collect_submodules("uvicorn")      # loops/protocolos carregados por nome
    + collect_submodules("dns")        # dnspython importa rdtypes dinamicamente
    + ["yaml", "psutil"]
)

datas = [
    (str(ROOT / "maxconnect" / "static"), "maxconnect/static"),
    (str(ROOT / "maxconnect" / "iata.json"), "maxconnect"),
    (str(ROOT / "config.example.yaml"), "."),
]

a = Analysis(
    [str(ROOT / "run.py")],
    pathex=[str(ROOT)],
    datas=datas,
    hiddenimports=hidden,
    excludes=["tkinter", "matplotlib", "numpy", "pandas", "PIL", "pytest", "IPython"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="MaxConnect",
    console=True,                      # janela de console mostra a URL, a senha inicial e os logs
    upx=False,                         # UPX aumenta falsos positivos de antivírus
    icon=str(ROOT / "packaging" / "maxconnect.ico") if IS_WIN else None,
    version=str(ROOT / "packaging" / "version_info.txt") if IS_WIN else None,
)
