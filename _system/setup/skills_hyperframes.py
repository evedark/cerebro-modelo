"""Instala ou atualiza as skills do HyperFrames e copia pra .claude/skills/ deste cérebro.

Uso, da raiz do cérebro:
  python _system/setup/skills_hyperframes.py              # baixa/atualiza e copia
  python _system/setup/skills_hyperframes.py --sem-baixar # só copia o que já está instalado

O `npx hyperframes skills` instala na pasta do usuário (~/.claude/skills). Este script copia as
skills de lá pra dentro do cérebro, pra elas valerem nele em qualquer máquina e pro Codex
(depois roda o sync pra .agents/skills/). Os testes das skills ficam fora do git (.gitignore).
"""
import shutil, subprocess, sys
from pathlib import Path

CEREBRO = Path(__file__).resolve().parents[2]
SKILLS = ["hyperframes", "hyperframes-cli", "hyperframes-registry", "media-use", "reverse-any-video", "style-sampling"]
ORIGEM = Path.home() / ".claude" / "skills"
DESTINO = CEREBRO / ".claude" / "skills"


def npx(*args):
    cmd = ["npx", "-y", "hyperframes", *args]
    return subprocess.run(cmd, cwd=Path.home(), stdin=subprocess.DEVNULL, shell=(sys.platform == "win32"), timeout=900)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--sem-baixar" not in sys.argv:
        if not (ORIGEM / "hyperframes" / "SKILL.md").exists():
            print("Instalando as skills do HyperFrames...")
            npx("skills")
        else:
            print("Atualizando as skills do HyperFrames...")
            npx("skills", "update")
    copiadas = []
    for nome in SKILLS:
        src = ORIGEM / nome
        if not (src / "SKILL.md").exists():
            print(f"  não achei {nome} em {ORIGEM} (pulada)")
            continue
        dst = DESTINO / nome
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("node_modules", "__pycache__", ".env*"))
        copiadas.append(nome)
    print(f"Copiadas pra .claude/skills/: {', '.join(copiadas) or 'nenhuma'}")
    sync = CEREBRO / "_system" / "sync-agent-skills.mjs"
    if copiadas and shutil.which("node") and sync.exists():
        subprocess.run(["node", str(sync)], cwd=CEREBRO)
    if not copiadas:
        sys.exit(1)


if __name__ == "__main__":
    main()
