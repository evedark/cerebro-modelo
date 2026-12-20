"""Envia um workflow (formato API) ao ComfyUI local e espera terminar.

Uso direto:  python comfy_run.py <workflow.json> <rotulo>
Como módulo: from comfy_run import run  ->  dict com status, segundos, pico de VRAM e arquivos.
Ver animacao/ferramentas/producao-local/README.md.
"""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path

# Configuração desta máquina (criada por _system/setup/configurar_comfy.py; fora do git).
_MAQ_ARQ = Path(__file__).resolve().parent / "maquina.json"
MAQ = json.load(open(_MAQ_ARQ, encoding="utf-8")) if _MAQ_ARQ.exists() else {}
API = os.environ.get("COMFY_API") or MAQ.get("comfy_api") or "http://127.0.0.1:8188"
# O ComfyUI salva em animacao/projetos/ (pasta de saída configurada na instalação).
SAIDA = os.environ.get("COMFY_OUTPUT") or MAQ.get("comfy_output") or str(Path(__file__).resolve().parents[2] / "projetos")


def vram_mb():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"])
        return int(out.decode().split()[0])
    except Exception:
        return -1


def run(graph, label="job", verbose=True):
    req = urllib.request.Request(API + "/prompt", data=json.dumps({"prompt": graph}).encode(),
                                 headers={"Content-Type": "application/json"})
    pid = json.load(urllib.request.urlopen(req))["prompt_id"]
    t0, peak = time.time(), 0
    while True:
        peak = max(peak, vram_mb())
        hist = json.load(urllib.request.urlopen(f"{API}/history/{pid}"))
        if pid in hist:
            h = hist[pid]
            st = h["status"].get("status_str")
            files = [os.path.join(SAIDA, im.get("subfolder", ""), im["filename"])
                     for o in h["outputs"].values() for im in o.get("images", [])]
            erro = None
            if st != "success":
                for m in h["status"].get("messages", []):
                    if m[0] == "execution_error":
                        erro = m[1].get("exception_message", "")[:500]
            res = {"label": label, "status": st, "segundos": round(time.time() - t0, 1),
                   "pico_vram_MB": peak, "arquivos": files, "erro": erro}
            if verbose:
                print(json.dumps({k: (v if k != "arquivos" else len(v)) for k, v in res.items()},
                                 ensure_ascii=False))
            return res
        time.sleep(2)


if __name__ == "__main__":
    run(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2])
