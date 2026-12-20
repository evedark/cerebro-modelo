"""Baixa os modelos da fila de animação pra pasta models do ComfyUI.

Uso (só Python padrão, sem instalar nada):
  python _system/setup/baixar_modelos.py --listar
  python _system/setup/baixar_modelos.py "D:/ComfyUI/models" basico fala
  python _system/setup/baixar_modelos.py "D:/ComfyUI/models" --conferir basico fala

- Pula o que já existe com o tamanho certo; retoma download interrompido (arquivo .part).
- Confere o espaço livre antes de começar.
- A lista de modelos, pacotes e tamanhos está em modelos.json, ao lado deste arquivo.
"""
import argparse, json, os, shutil, sys, time, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
LISTA = json.load(open(AQUI / "modelos.json", encoding="utf-8"))


def gb(n):
    return f"{n / 1e9:.1f} GB"


def escolher(pacotes):
    return [m for m in LISTA["modelos"] if m["pacote"] in pacotes]


def baixar(m, destino):
    final = destino / m["pasta"] / m["salvar_como"]
    final.parent.mkdir(parents=True, exist_ok=True)
    if final.exists() and final.stat().st_size == m["bytes"]:
        print(f"  ok      {m['salvar_como']} (já estava)")
        return True
    parte = final.with_name(final.name + ".part")
    inicio = parte.stat().st_size if parte.exists() else 0
    if inicio > m["bytes"]:
        parte.unlink()
        inicio = 0
    if inicio == m["bytes"]:
        os.replace(parte, final)
        print(f"  ok      {m['salvar_como']} (terminado antes)")
        return True
    req = urllib.request.Request(m["url"], headers={"User-Agent": "cerebro-modelo-setup"})
    if inicio:
        req.add_header("Range", f"bytes={inicio}-")
    print(f"  baixando {m['salvar_como']} ({gb(m['bytes'])}){' retomando' if inicio else ''}")
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(parte, "ab" if inicio and r.status == 206 else "wb") as f:
            if inicio and r.status != 206:
                inicio = 0
            feito, t0, ultimo = inicio, time.time(), 0
            while True:
                bloco = r.read(8 * 1024 * 1024)
                if not bloco:
                    break
                f.write(bloco)
                feito += len(bloco)
                if time.time() - ultimo > 15:
                    vel = (feito - inicio) / max(time.time() - t0, 1)
                    print(f"           {feito * 100 // m['bytes']}%  {vel / 1e6:.0f} MB/s", flush=True)
                    ultimo = time.time()
    except Exception as e:
        print(f"  ERRO    {m['salvar_como']}: {e}. Rode de novo: o download continua de onde parou.")
        return False
    if parte.stat().st_size != m["bytes"]:
        print(f"  ERRO    {m['salvar_como']}: tamanho {parte.stat().st_size}, esperado {m['bytes']}. Apague o .part e rode de novo.")
        return False
    os.replace(parte, final)
    print(f"  ok      {m['salvar_como']}")
    return True


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("models", nargs="?", help="pasta models do ComfyUI")
    ap.add_argument("pacotes", nargs="*", help="basico, fala, fala-alternativa")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--conferir", action="store_true", help="só confere o que já existe, sem baixar")
    a = ap.parse_args()

    if a.listar or not a.models:
        for p, desc in LISTA["pacotes"].items():
            ms = escolher([p])
            print(f"{p}: {desc} {len(ms)} arquivos, {gb(sum(m['bytes'] for m in ms))}")
        return
    pacotes = a.pacotes or ["basico"]
    desconhecidos = [p for p in pacotes if p not in LISTA["pacotes"]]
    if desconhecidos:
        sys.exit(f"Pacote desconhecido: {desconhecidos}. Use --listar.")
    destino = Path(a.models)
    ms = escolher(pacotes)

    if a.conferir:
        faltam = [m for m in ms if not ((destino / m["pasta"] / m["salvar_como"]).exists()
                                        and (destino / m["pasta"] / m["salvar_como"]).stat().st_size == m["bytes"])]
        for m in ms:
            print(("  FALTA   " if m in faltam else "  ok      ") + f"{m['pasta']}/{m['salvar_como']}")
        sys.exit(1 if faltam else 0)

    destino.mkdir(parents=True, exist_ok=True)
    falta = sum(m["bytes"] - ((destino / m["pasta"] / m["salvar_como"]).stat().st_size
                              if (destino / m["pasta"] / m["salvar_como"]).exists() else 0) for m in ms)
    livre = shutil.disk_usage(destino).free
    print(f"Pacotes {pacotes}: {len(ms)} arquivos. Falta baixar {gb(max(falta, 0))}; livre no disco: {gb(livre)}.")
    if falta > livre - 5e9:
        sys.exit("Espaço insuficiente (deixe ao menos 5 GB sobrando). Libere espaço ou escolha outro disco.")
    erros = [m["salvar_como"] for m in ms if not baixar(m, destino)]
    if erros:
        sys.exit(f"{len(erros)} com erro: {erros}")
    print("Tudo baixado e conferido.")


if __name__ == "__main__":
    main()
