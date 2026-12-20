"""Baixa o motion guide (github.com/cth9191/cpp-motion-guide, MIT) pra animacao/ferramentas/motion-guide/.

Uso, da raiz do cérebro:  python _system/setup/baixar_motion_guide.py
A pasta já tem dois arquivos nossos (LEIA-ME.md e render.cmd), então o clone vai pra uma pasta
temporária e é movido pra dentro, sem sobrescrever nada. O .git do autor vem junto: depois dá pra
atualizar com  git -C animacao/ferramentas/motion-guide pull
"""
import shutil, subprocess, sys
from pathlib import Path

URL = "https://github.com/cth9191/cpp-motion-guide"
CEREBRO = Path(__file__).resolve().parents[2]
DESTINO = CEREBRO / "animacao" / "ferramentas" / "motion-guide"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if (DESTINO / "guide.py").exists():
        print("O motion guide já está baixado. Pra atualizar: git -C animacao/ferramentas/motion-guide pull")
        return
    tmp = DESTINO.parent / "_motion-guide-baixando"
    if tmp.exists():
        shutil.rmtree(tmp)
    subprocess.run(["git", "clone", "--depth", "1", URL, str(tmp)], check=True)
    DESTINO.mkdir(parents=True, exist_ok=True)
    for item in tmp.iterdir():
        alvo = DESTINO / item.name
        if alvo.exists():
            print(f"  mantido o nosso: {item.name}")
            continue
        shutil.move(str(item), str(alvo))
    shutil.rmtree(tmp, ignore_errors=True)
    print("Motion guide baixado em", DESTINO.relative_to(CEREBRO))


if __name__ == "__main__":
    main()
