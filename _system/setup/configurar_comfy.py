"""Configura o ComfyUI Desktop pra fila de animação deste cérebro.

Uso (com o ComfyUI FECHADO), da raiz do cérebro:
  python _system/setup/configurar_comfy.py --models "D:/ComfyUI/models"
  python _system/setup/configurar_comfy.py --models "D:/ComfyUI/models" --tts "D:/ComfyUI/tts/Irodori-TTS"
  python _system/setup/configurar_comfy.py --mostrar
  python _system/setup/configurar_comfy.py --models "D:/ComfyUI/models" --tts "D:/ComfyUI/tts/Irodori-TTS" --so-maquina

O que faz:
1. No settings.json do Comfy Desktop: a pasta de modelos vira --models e a pasta de saída vira
   animacao/projetos/ deste cérebro (assim toda mídia cai dentro do projeto). Guarda uma cópia
   do arquivo antigo (.bak-cerebro) antes de mudar.
2. Instala o nó ComfyUI-GGUF (os vídeos usam modelos .gguf), se faltar.
3. Grava animacao/ferramentas/producao-local/maquina.json, que a fila lê (pastas e Pythons desta máquina).

Testado com o Comfy Desktop 1.3 no Windows. Em outra versão ou no Mac, se o settings.json não for
encontrado, o script diz o que configurar à mão na tela de configurações do app.
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

CEREBRO = Path(__file__).resolve().parents[2]
SAIDA = CEREBRO / "animacao" / "projetos"
MAQUINA = CEREBRO / "animacao" / "ferramentas" / "producao-local" / "maquina.json"


def pasta_app():
    if os.name == "nt":
        return Path(os.environ.get("APPDATA", "")) / "Comfy Desktop"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Comfy Desktop"
    return Path.home() / ".config" / "Comfy Desktop"


def comfy_aberto():
    import urllib.request
    try:
        urllib.request.urlopen("http://127.0.0.1:8188/system_stats", timeout=3)
        return True
    except Exception:
        return False


def instalacao(app):
    """Caminho da instalação local (a pasta que tem ComfyUI/main.py) e o Python dela."""
    try:
        insts = json.load(open(app / "installations.json", encoding="utf-8"))
    except Exception:
        return None, None
    for i in insts:
        p = i.get("installPath")
        if not p:
            continue
        raiz = Path(p)
        for comfy in (raiz / "ComfyUI", raiz):
            if (comfy / "main.py").exists():
                for py in (comfy / ".venv" / "Scripts" / "python.exe", comfy / ".venv" / "bin" / "python",
                           raiz / ".venv" / "Scripts" / "python.exe", raiz / ".venv" / "bin" / "python"):
                    if py.exists():
                        return comfy, py
                return comfy, None
    return None, None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", help="pasta onde ficam (ou vão ficar) os modelos")
    ap.add_argument("--input", help="pasta de entrada do ComfyUI (padrão: a irmã da pasta models, 'input')")
    ap.add_argument("--tts", help="pasta do Irodori-TTS, se instalado")
    ap.add_argument("--mostrar", action="store_true", help="só mostra a configuração atual")
    ap.add_argument("--so-maquina", action="store_true", help="só regrava o maquina.json (pode rodar com o ComfyUI aberto)")
    a = ap.parse_args()

    app = pasta_app()
    cfg_arq = app / "settings.json"
    comfy, py = instalacao(app)

    if a.mostrar:
        print("Pasta do app:", app, "(existe)" if app.exists() else "(não achei)")
        if cfg_arq.exists():
            s = json.load(open(cfg_arq, encoding="utf-8"))
            for k in ("modelsDirs", "inputDir", "outputDir", "installDir"):
                print(f"  {k}: {s.get(k)}")
        print("Instalação:", comfy, "| Python:", py)
        print("maquina.json:", json.load(open(MAQUINA, encoding="utf-8")) if MAQUINA.exists() else "ainda não existe")
        return

    if not a.models:
        sys.exit("Diga onde ficam os modelos: --models \"D:/ComfyUI/models\"")
    if not a.so_maquina and comfy_aberto():
        sys.exit("O ComfyUI está aberto. Feche o app (inclusive na bandeja do sistema) e rode de novo.")

    models = Path(a.models).resolve()
    entrada = Path(a.input).resolve() if a.input else models.parent / "input"
    for p in (models, entrada, SAIDA):
        p.mkdir(parents=True, exist_ok=True)

    # 1. settings.json do Comfy Desktop
    if a.so_maquina:
        pass
    elif cfg_arq.exists():
        bak = cfg_arq.with_name("settings.json.bak-cerebro")
        if not bak.exists():
            shutil.copy2(cfg_arq, bak)
        s = json.load(open(cfg_arq, encoding="utf-8"))
        s["modelsDirs"] = [str(models)]
        s["inputDir"] = str(entrada)
        s["outputDir"] = str(SAIDA)
        tmp = cfg_arq.with_suffix(".tmp")
        json.dump(s, open(tmp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        os.replace(tmp, cfg_arq)
        print(f"Comfy Desktop configurado: modelos em {models}, entrada em {entrada}, saída em {SAIDA}.")
        print(f"Cópia do arquivo anterior: {bak}")
    else:
        print("Não achei o settings.json do Comfy Desktop em", app)
        print("Abra o app > Configurações e ponha, à mão:")
        print(f"  pasta de modelos: {models}\n  pasta de entrada: {entrada}\n  pasta de saída:   {SAIDA}")

    # 2. nó ComfyUI-GGUF
    if a.so_maquina:
        pass
    elif comfy:
        nos = comfy / "custom_nodes"
        gguf = nos / "ComfyUI-GGUF"
        if not gguf.exists():
            print("Instalando o nó ComfyUI-GGUF...")
            subprocess.run(["git", "clone", "--depth", "1", "https://github.com/city96/ComfyUI-GGUF", str(gguf)], check=True)
        if py and (gguf / "requirements.txt").exists():
            subprocess.run([str(py), "-m", "pip", "install", "-q", "-r", str(gguf / "requirements.txt")], check=False)
        print("Nó ComfyUI-GGUF: ok")
    else:
        print("Não achei a instalação do ComfyUI. Instale o nó ComfyUI-GGUF pelo Manager do app (busque 'GGUF', autor city96).")

    # 3. maquina.json da fila
    tts = Path(a.tts).resolve() if a.tts else None
    tts_py = None
    if tts:
        for c in (tts / ".venv" / "Scripts" / "python.exe", tts / ".venv" / "bin" / "python"):
            if c.exists():
                tts_py = c
    maq = {
        "_leia": "Configuração desta máquina pra fila (fila.py). Gerado por _system/setup/configurar_comfy.py. Fica fora do git.",
        "criado": time.strftime("%Y-%m-%d"),
        "comfy_api": "http://127.0.0.1:8188",
        "comfy_input": str(entrada),
        "comfy_output": str(SAIDA),
        "comfy_python": str(py) if py else None,
        "tts_dir": str(tts) if tts else None,
        "tts_python": str(tts_py) if tts_py else None,
        "hf_home": str(models.parent / "hf-cache"),
    }
    json.dump(maq, open(MAQUINA, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("Configuração da fila gravada em", MAQUINA.relative_to(CEREBRO))


if __name__ == "__main__":
    main()
