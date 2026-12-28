# PyInstaller recipe: a one-folder build in dist/pac-man/ (see "make build").
# It builds for the system it runs on; it cannot cross-compile.

a = Analysis(
    ["pac-man.py"],
    pathex=["."],
    hiddenimports=["mazegenerator"],   # the assigned wheel
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="pac-man",
    console=True,                      # keeps the config warnings visible
)
coll = COLLECT(exe, a.binaries, a.datas, name="pac-man")
