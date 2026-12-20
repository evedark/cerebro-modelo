"""Confere o que a animação precisa nesta máquina e diz o que falta.

Uso, da raiz do cérebro:  python _system/setup/checar.py
Não instala nem muda nada. Sai com código 0 se o essencial está ok.
"""
import json, re, shutil, subprocess, sys, urllib.request
from pathlib import Path

CEREBRO = Path(__file__).resolve().parents[2]
ANIM = CEREBRO / "animacao"
MAQUINA = ANIM / "ferramentas" / "producao-local" / "maquina.json"
linhas, falhas = [], []


def rodar(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, shell=isinstance(cmd, str))
        return (r.stdout or r.stderr).strip()
    except Exception:
        return ""


def item(nome, ok, detalhe, essencial=True):
    linhas.append(f"  {'ok  ' if ok else ('FALTA' if essencial else 'aviso')}  {nome}: {detalhe}")
    if not ok and essencial:
        falhas.append(nome)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("Básico")
    item("git", bool(shutil.which("git")), rodar(["git", "--version"]) or "instale o Git")
    nv = rodar(["node", "--version"]) if shutil.which("node") else ""
    m = re.match(r"v(\d+)", nv)
    item("Node 22+", bool(m and int(m.group(1)) >= 22), nv or "instale o Node.js LTS (22 ou mais)")
    ff = rodar(["ffmpeg", "-version"]).splitlines()[:1]
    item("FFmpeg", bool(ff), ff[0][:60] if ff else "instale o FFmpeg")
    item("Python", True, sys.version.split()[0])
    print("\n".join(linhas)); linhas.clear()

    print("\nPlaca de vídeo")
    gpu = rodar(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"]) if shutil.which("nvidia-smi") else ""
    if gpu:
        mem = re.search(r"(\d+)\s*MiB", gpu)
        vram = int(mem.group(1)) / 1024 if mem else 0
        item("NVIDIA", vram >= 11.5, f"{gpu} ({'dá pra rodar a fila' if vram >= 11.5 else 'menos de 12 GB: a fila de vídeo vai faltar memória'})", essencial=False)
    else:
        item("NVIDIA", False, "sem placa NVIDIA: use o estúdio sem a geração local (vídeo em serviço pago)", essencial=False)
    print("\n".join(linhas)); linhas.clear()

    print("\nComfyUI e fila")
    maq = json.load(open(MAQUINA, encoding="utf-8")) if MAQUINA.exists() else None
    item("maquina.json", bool(maq), "ok" if maq else "rode _system/setup/configurar_comfy.py", essencial=False)
    api = (maq or {}).get("comfy_api", "http://127.0.0.1:8188")
    try:
        st = json.load(urllib.request.urlopen(api + "/system_stats", timeout=4))
        item("ComfyUI aberto", True, f"{api}, ComfyUI {st.get('system', {}).get('comfyui_version', '?')}", essencial=False)
    except Exception:
        item("ComfyUI aberto", False, f"não respondeu em {api} (normal se o app estiver fechado)", essencial=False)
    if maq and maq.get("comfy_input"):
        models = Path(maq["comfy_input"]).parent / "models"
        r = subprocess.run([sys.executable, str(CEREBRO / "_system/setup/baixar_modelos.py"), str(models), "--conferir", "basico"],
                           capture_output=True, text=True)
        item("modelos (básico)", r.returncode == 0, f"em {models}" if r.returncode == 0 else f"faltam arquivos em {models}: rode baixar_modelos.py", essencial=False)
        r = subprocess.run([sys.executable, str(CEREBRO / "_system/setup/baixar_modelos.py"), str(models), "--conferir", "fala"],
                           capture_output=True, text=True)
        item("modelos (fala)", r.returncode == 0, "ok" if r.returncode == 0 else "não baixados (lip sync fica de fora)", essencial=False)
        tts = maq.get("tts_python")
        item("voz (Irodori-TTS)", bool(tts and Path(tts).exists()), tts or "não instalado (a etapa de vozes é pulada)", essencial=False)
    print("\n".join(linhas)); linhas.clear()

    print("\nMotion guide e HyperFrames")
    mg = ANIM / "ferramentas" / "motion-guide"
    item("motion guide", (mg / "guide.py").exists() or (mg / "mac_guide.py").exists(),
         "baixado" if (mg / "guide.py").exists() else "rode o passo do motion guide da instalação", essencial=False)
    if sys.platform == "win32":
        vs = list(Path("C:/Program Files (x86)/Microsoft Visual Studio").glob("*/*/VC/Auxiliary/Build/vcvars64.bat")) + \
             list(Path("C:/Program Files/Microsoft Visual Studio").glob("*/*/VC/Auxiliary/Build/vcvars64.bat"))
        item("compilador C++ (VS Build Tools)", bool(vs), str(vs[0].parents[3]) if vs else "instale o Visual Studio Build Tools com C++", essencial=False)
    hf = rodar("npx --no-install hyperframes --version") if shutil.which("npx") else ""
    item("HyperFrames", bool(re.match(r"\d+\.\d+", hf or "")), hf or "roda na primeira vez com npx hyperframes", essencial=False)
    sk = CEREBRO / ".claude" / "skills" / "hyperframes" / "SKILL.md"
    item("skills do HyperFrames", sk.exists(), "no cérebro" if sk.exists() else "rode o passo do HyperFrames da instalação", essencial=False)
    print("\n".join(linhas))

    print("\n" + ("Essencial ok." if not falhas else f"Falta o essencial: {', '.join(falhas)}"))
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
