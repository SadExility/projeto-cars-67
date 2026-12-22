import os, shutil, subprocess, urllib.request, zipfile
from pathlib import Path

VER = "4.3"
URL = f"https://github.com/godotengine/godot/releases/download/{VER}-stable/"
raiz = Path(__file__).resolve().parent
tmp = Path("/tmp/godot")
tmp.mkdir(exist_ok=True)

def baixar(nome):
    destino = tmp / nome
    print("Baixando", nome, flush=True)
    urllib.request.urlretrieve(URL + nome, destino)
    return zipfile.ZipFile(destino)

# projeto: solto no repositório ou dentro do drift-godot.zip
projeto = raiz
if not (projeto / "project.godot").exists():
    projeto = tmp / "projeto"
    zipfile.ZipFile(raiz / "drift-godot.zip").extractall(projeto)

editor = f"Godot_v{VER}-stable_linux.x86_64"
baixar(editor + ".zip").extractall(tmp)
os.chmod(tmp / editor, 0o755)

modelos = Path.home() / f".local/share/godot/export_templates/{VER}.stable"
modelos.mkdir(parents=True, exist_ok=True)
with baixar(f"Godot_v{VER}-stable_export_templates.tpz") as z:
    for nome in z.namelist():
        if "web" in nome or nome.endswith("version.txt"):
            (modelos / Path(nome).name).write_bytes(z.read(nome))

saida = raiz / "build"
shutil.rmtree(saida, ignore_errors=True)
saida.mkdir()
godot = [str(tmp / editor), "--headless", "--path", str(projeto)]
subprocess.run(godot + ["--import"], check=True)
subprocess.run(godot + ["--export-release", "Web", str(saida / "index.html")], check=True)
if not (saida / "index.wasm").exists():
    raise SystemExit("A exportação falhou; veja as mensagens acima.")
print("Jogo compilado em build/")
