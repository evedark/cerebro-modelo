"""Linha de produção local de um episódio: vozes -> vídeos -> montagem.

Uso (na raiz do cérebro, com o Python do ComfyUI, que está em maquina.json > comfy_python):
  <python do ComfyUI> animacao/ferramentas/producao-local/fila.py \
      animacao/projetos/exemplo-curta/ep01-planos.json tudo [--so 03,04] [--takes 2] [--refazer]

Etapas: vozes | videos | montar | tudo. Cada etapa pula o que já está pronto (estado em
<saida>/estado.json), então dá pra parar a fila e retomar depois. O log fica em <saida>/fila.log.
Formato da lista de planos, regras e decisões: animacao/ferramentas/producao-local/README.md.
"""
import argparse, json, math, os, subprocess, sys, time, urllib.request, wave
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
VAULT = AQUI.parents[2]   # producao-local -> ferramentas -> animacao -> raiz do cérebro
sys.path.insert(0, str(AQUI))
from comfy_run import API, MAQ, SAIDA as COMFY_OUT, run as comfy  # noqa: E402

COMFY_IN = Path(MAQ["comfy_input"]) if MAQ.get("comfy_input") else None
TTS_DIR = Path(MAQ["tts_dir"]) if MAQ.get("tts_dir") else None
TTS_PY = Path(MAQ["tts_python"]) if MAQ.get("tts_python") else None
HF_HOME = MAQ.get("hf_home")
W, H, FPS = 720, 1280, 24   # saída da montagem (9:16)
GW, GH = 480, 832           # resolução de geração (Wan 480p, 9:16)
SR = 48000
LOG = None


def log(msg):
    linha = time.strftime("%H:%M:%S ") + msg
    print(linha, flush=True)
    if LOG:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linha + "\n")


def caminho(rel):
    return Path(rel) if os.path.isabs(rel) else VAULT / rel


# ---------- estado ----------

def carregar(arq):
    cfg = json.load(open(arq, encoding="utf-8"))
    saida = caminho(cfg["saida"])
    saida.mkdir(parents=True, exist_ok=True)
    est = saida / "estado.json"
    estado = json.load(open(est, encoding="utf-8")) if est.exists() else {}
    estado.setdefault("vozes", {})
    estado.setdefault("videos", {})
    return cfg, saida, estado, est


def salvar(estado, est):
    tmp = est.with_suffix(".tmp")
    json.dump(estado, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, est)


# ---------- áudio ----------

def ler_audio(path):
    c = av.open(str(path))
    rs = av.AudioResampler(format="flt", layout="mono", rate=SR)
    partes = []
    for fr in c.decode(audio=0):
        partes += [r.to_ndarray().reshape(-1) for r in rs.resample(fr)]
    partes += [r.to_ndarray().reshape(-1) for r in rs.resample(None)]
    c.close()
    return np.concatenate(partes).astype(np.float32) if partes else np.zeros(0, np.float32)


def gravar_wav(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((a * 32767).astype("<i2").tobytes())


def gravar_mp4(path, quadros, fps, size, audio=None):
    """quadros: iterável de PIL.Image no tamanho size; audio: mono float32 em SR."""
    c = av.open(str(path), "w")
    vs = c.add_stream("libx264", rate=fps)
    vs.width, vs.height = size
    vs.pix_fmt = "yuv420p"
    vs.options = {"crf": "19", "preset": "medium"}
    ast = None
    if audio is not None:
        try:
            ast = c.add_stream("aac", rate=SR, layout="stereo")
        except TypeError:
            ast = c.add_stream("aac", rate=SR)
    for im in quadros:
        for pk in vs.encode(av.VideoFrame.from_image(im.convert("RGB"))):
            c.mux(pk)
    for pk in vs.encode():
        c.mux(pk)
    if ast is not None:
        st = np.stack([audio, audio]).astype(np.float32)
        for i in range(0, st.shape[1], 1024):
            fr = av.AudioFrame.from_ndarray(np.ascontiguousarray(st[:, i:i + 1024]), format="fltp", layout="stereo")
            fr.sample_rate = SR
            fr.pts = i
            for pk in ast.encode(fr):
                c.mux(pk)
        for pk in ast.encode():
            c.mux(pk)
    c.close()


# ---------- imagem ----------

def quadro_de(cfg, pl):
    q = pl.get("quadro")
    return caminho(cfg["quadros"]) / q if q else None


def recortar(img, rec, ratio):
    """rec = [x0, y0, x1, y1] em fração da imagem; depois corta no centro na proporção ratio (w/h)."""
    w, h = img.size
    if rec:
        x0, y0, x1, y1 = rec
        img = img.crop((round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h)))
        w, h = img.size
    if w / h > ratio:
        nw = round(h * ratio)
        x = (w - nw) // 2
        img = img.crop((x, 0, x + nw, h))
    else:
        nh = round(w / ratio)
        y = (h - nh) // 2
        img = img.crop((0, y, w, y + nh))
    return img


def fonte(tam, negrito=True):
    nomes = (["segoeuib.ttf", "arialbd.ttf"] if negrito else []) + ["segoeui.ttf", "arial.ttf"]
    for n in nomes:
        p = Path(r"C:\Windows\Fonts") / n
        if p.exists():
            return ImageFont.truetype(str(p), tam)
    return ImageFont.load_default()


def quebrar(draw, texto, f, largura):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if draw.textlength(teste, font=f) <= largura or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    return linhas + ([atual] if atual else [])


def escrever(im, texto, y, tam, ancora="baixo", negrito=True):
    d = ImageDraw.Draw(im)
    f = fonte(tam, negrito)
    linhas = quebrar(d, texto, f, W - 100)
    alt = tam + 12
    y0 = y - alt * len(linhas) if ancora == "baixo" else (y - alt * len(linhas) // 2 if ancora == "centro" else y)
    for i, ln in enumerate(linhas):
        d.text((W / 2, y0 + i * alt), ln, font=f, fill="white", anchor="ma", stroke_width=4, stroke_fill="black")


# ---------- vozes ----------

def chave_fala(f, cfg):
    """Muda quando muda o texto, o estilo, a semente ou o arquivo de referência da voz."""
    ref = caminho(cfg["vozes"][f["quem"]]["ref"])
    marca = int(ref.stat().st_mtime) if ref.exists() else 0
    return json.dumps([f["quem"], f["texto"], f.get("estilo"), f.get("seed", 1), marca], ensure_ascii=False)


def liberar_vram():
    try:
        req = urllib.request.Request(API + "/free", data=json.dumps({"unload_models": True, "free_memory": True}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)
        time.sleep(3)
    except Exception:
        pass


def gerar_vozes(cfg, saida, estado, est, planos, refazer):
    todo = []
    for pl in planos:
        for i, f in enumerate(pl.get("falas", [])):
            k = f'{pl["id"]}-{i + 1}'
            e = estado["vozes"].get(k)
            if e and not refazer and e.get("chave") == chave_fala(f, cfg) and Path(e["arquivo"]).exists():
                continue
            todo.append((k, f))
    # Fala gravada ou gerada fora (falas/<plano>-<n>-<quem>.wav): usa o arquivo como está.
    pasta_falas = saida / "falas"
    resto = []
    for k, f in todo:
        manual = pasta_falas / f'{k}-{f["quem"]}.wav'
        if manual.exists():
            dur = len(ler_audio(manual)) / SR
            estado["vozes"][k] = {"chave": chave_fala(f, cfg), "arquivo": str(manual), "dur": round(dur, 2), "manual": True}
            log(f"vozes: {k} usa o arquivo que já estava em falas/ ({dur:.1f} s)")
        else:
            resto.append((k, f))
    todo = resto
    salvar(estado, est)
    if not todo:
        log("vozes: nada a fazer")
        return
    if not (TTS_PY and TTS_PY.exists()):
        log(f"vozes: o motor de voz (Irodori-TTS) não está instalado nesta máquina; {len(todo)} fala(s) sem áudio. "
            "Grave ou gere cada uma e salve em falas/<plano>-<n>-<quem>.wav (README da produção local, seção Voz).")
        return
    liberar_vram()
    pasta = saida / "falas"
    pasta.mkdir(exist_ok=True)
    env = dict(os.environ, **({"HF_HOME": HF_HOME} if HF_HOME else {}))
    for k, f in todo:
        voz = cfg["vozes"][f["quem"]]
        out = pasta / f'{k}-{f["quem"]}.wav'
        for velho in (out, out.with_name(out.stem + "_001.wav")):
            if velho.exists():
                velho.unlink()
        cmd = [str(TTS_PY), "infer.py", "--hf-checkpoint", cfg.get("tts_checkpoint", "Aratako/Irodori-TTS-v5-Small"),
               "--ref-wav", str(caminho(voz["ref"])), "--style-caption", f.get("estilo") or voz["estilo"],
               "--text", f["texto"], "--num-candidates", "1", "--seed", str(f.get("seed", 1)), "--output-wav", str(out)]
        t0 = time.time()
        r = subprocess.run(cmd, cwd=TTS_DIR, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        alt = out.with_name(out.stem + "_001.wav")
        if not out.exists() and alt.exists():
            os.replace(alt, out)
        if r.returncode != 0 or not out.exists():
            log(f"vozes: ERRO em {k}: {(r.stderr or r.stdout)[-600:]}")
            continue
        dur = len(ler_audio(out)) / SR
        estado["vozes"][k] = {"chave": chave_fala(f, cfg), "arquivo": str(out), "dur": round(dur, 2)}
        salvar(estado, est)
        log(f'vozes: {k} {f["quem"]} {dur:.1f} s de fala ({time.time() - t0:.0f} s)')


def dur_efetiva(pl, estado):
    d = pl["dur"]
    if pl["tipo"] == "fala" and pl.get("falas"):
        v = estado["vozes"].get(f'{pl["id"]}-1')
        if v:
            d = max(d, pl["falas"][0].get("inicio", 0.3) + v["dur"] + 0.3)
    return round(d, 2)


# ---------- vídeos ----------

def quadros_wan(seg, fps, maximo):
    n = 4 * math.ceil(seg * fps / 4) + 1
    return max(17, min(n, maximo))


def gerar_videos(cfg, saida, estado, est, planos, takes, refazer):
    try:
        urllib.request.urlopen(API + "/system_stats", timeout=5)
    except Exception:
        log("videos: o ComfyUI não está respondendo em " + API + ". Abra o Comfy Desktop e rode de novo.")
        return
    if COMFY_IN is None:
        log("videos: falta a configuração da máquina (maquina.json). Rode _system/setup/configurar_comfy.py.")
        return
    if os.path.relpath(saida, COMFY_OUT).startswith(".."):
        log(f"videos: a saída {saida} precisa ficar dentro de {COMFY_OUT} (pasta de saída do ComfyUI)")
        return
    ep = cfg["episodio"]
    estilo = cfg.get("estilo_prompt", "")
    neg = cfg["negativo"]
    pasta_takes = saida / "takes"
    pasta_takes.mkdir(exist_ok=True)
    (COMFY_IN / ep).mkdir(parents=True, exist_ok=True)
    for pl in planos:
        if pl["tipo"] not in ("animar", "fala"):
            continue
        q = quadro_de(cfg, pl)
        if not q or not q.exists():
            log(f'videos: {pl["id"]} sem quadro ({pl.get("quadro")}), pulado')
            continue
        falas = pl.get("falas", []) if pl["tipo"] == "fala" else []
        assin = json.dumps([pl["tipo"], pl.get("quadro"), pl.get("recorte"), pl.get("movimento"),
                            [chave_fala(f, cfg) for f in falas], [f.get("inicio") for f in falas]], ensure_ascii=False)
        ev = estado["videos"].setdefault(pl["id"], {})
        if refazer or ev.get("assinatura") != assin:
            ev.clear()
            ev.update({"assinatura": assin, "takes": []})
        ev["takes"] = [t for t in ev["takes"] if Path(t["clipe"]).exists()]
        if len(ev["takes"]) >= takes:
            continue
        img = recortar(Image.open(q).convert("RGB"), pl.get("recorte"), GW / GH).resize((GW, GH), Image.LANCZOS)
        img.save(COMFY_IN / ep / f'{pl["id"]}.png')
        seg = dur_efetiva(pl, estado)
        audio = None
        if pl["tipo"] == "fala":
            v = estado["vozes"].get(f'{pl["id"]}-1')
            if not v:
                log(f'videos: {pl["id"]} sem a fala gerada, pulado')
                continue
            ini = falas[0].get("inicio", 0.3)
            voz = ler_audio(v["arquivo"])
            audio = np.zeros(int(seg * SR), np.float32)
            a = int(ini * SR)
            audio[a:a + len(voz)] = voz[: len(audio) - a]
            gravar_wav(COMFY_IN / f'{ep}-{pl["id"]}.wav', audio)
        for n in range(len(ev["takes"]) + 1, takes + 1):
            seed = int(pl.get("seed", 101 * sum(map(ord, pl["id"])))) + n
            stamp = time.strftime("%m%d%H%M%S")
            if pl["tipo"] == "animar":
                fps = 16
                nq = quadros_wan(seg + 0.4, fps, 81)
                g = json.load(open(AQUI / "workflows" / "video-sem-fala-wan22-i2v.json", encoding="utf-8"))
                g["21"]["inputs"].update(width=GW, height=GH, length=nq)
                g["22"]["inputs"]["noise_seed"] = seed
                g["23"]["inputs"]["noise_seed"] = seed
            else:
                fps = 25
                maximo = cfg.get("max_quadros_fala", 97)
                nq = quadros_wan(seg, fps, maximo)
                if 4 * math.ceil(seg * fps / 4) + 1 > maximo:
                    log(f'videos: AVISO {pl["id"]}: a fala pede {seg:.1f} s, mais que {maximo} quadros; a boca para no fim do vídeo')
                g = json.load(open(AQUI / "workflows" / "fala-lipsync-infinitetalk.json", encoding="utf-8"))
                g["30"]["inputs"]["audio"] = f'{ep}-{pl["id"]}.wav'
                g["21"]["inputs"].update(width=GW, height=GH, length=nq)
                g["22"]["inputs"]["seed"] = seed
            g["17"]["inputs"]["text"] = estilo + pl["movimento"]
            g["18"]["inputs"]["text"] = neg
            g["20"]["inputs"]["image"] = f'{ep}/{pl["id"]}.png'
            # os PNG caem em <saida>/frames/, dentro do gerados/ do projeto (o ComfyUI salva em animacao/projetos/)
            rel = Path(os.path.relpath(saida / "frames", COMFY_OUT)).as_posix()
            g["25"]["inputs"]["filename_prefix"] = f'{rel}/{pl["id"]}/t{n}-{stamp}/frame'
            log(f'videos: {pl["id"]} take {n}/{takes} ({pl["tipo"]}, {nq} quadros a {fps} fps)...')
            res = comfy(g, f'{pl["id"]}-t{n}', verbose=False)
            if res["status"] != "success" or not res["arquivos"]:
                log(f'videos: ERRO em {pl["id"]} take {n}: {res.get("erro")}')
                break
            frames = sorted(res["arquivos"])
            clipe = pasta_takes / f'{pl["id"]}-t{n}.mp4'
            gravar_mp4(clipe, (Image.open(f) for f in frames), fps, (GW, GH), audio)
            ev["takes"].append({"n": n, "seed": seed, "fps": fps, "frames": frames, "clipe": str(clipe),
                                "segundos": res["segundos"], "pico_vram_MB": res["pico_vram_MB"]})
            salvar(estado, est)
            log(f'videos: {pl["id"]} take {n} pronto em {res["segundos"] / 60:.1f} min, pico {res["pico_vram_MB"] / 1024:.1f} GB')


# ---------- montagem ----------

def cobrir(img, box_src=None):
    """Redimensiona cobrindo 720x1280 (corta o excesso no centro)."""
    w, h = img.size
    if box_src is None:
        box_src = (0, 0, w, h)
    x0, y0, x1, y1 = box_src
    bw, bh = x1 - x0, y1 - y0
    if bw / bh > W / H:
        nw = bh * W / H
        x0 += (bw - nw) / 2
        x1 = x0 + nw
    else:
        nh = bw * H / W
        y0 += (bh - nh) / 2
        y1 = y0 + nh
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x1, y1))


def ler_mp4(caminho):
    """Quadros (PIL) e fps de um MP4 posto à mão em takes/."""
    with av.open(str(caminho)) as c:
        st = c.streams.video[0]
        fps = float(st.average_rate or 24)
        return [fr.to_image() for fr in c.decode(st)], fps


def montar(cfg, saida, estado, planos, nome):
    itens, t = [], 0.0
    for pl in planos:
        q = quadro_de(cfg, pl)
        manual = saida / "takes" / f'{pl["id"]}-t{pl.get("take", 1)}.mp4'
        tem_manual = pl["tipo"] in ("animar", "fala") and manual.exists()
        falta = pl["tipo"] != "preto" and (not q or not q.exists()) and not tem_manual
        d = dur_efetiva(pl, estado)
        if falta and pl.get("se_faltar") == "estender" and itens:
            itens[-1]["dur"] += d
            itens[-1]["falas"] += [(t + f.get("inicio", 0.3), pl["id"], i, f) for i, f in enumerate(pl.get("falas", []))]
            t += d
            continue
        it = {"pl": pl, "ini": t, "dur": d, "tag": None, "frames": None,
              "falas": [(t + f.get("inicio", 0.3), pl["id"], i, f) for i, f in enumerate(pl.get("falas", []))]}
        if pl["tipo"] == "preto":
            it["modo"] = "preto"
        elif falta:
            it["modo"] = "falta"
            it["tag"] = f'plano {pl["id"]} · falta quadro ({pl.get("quadro")})'
        else:
            if q and q.exists():
                it["still"] = recortar(Image.open(q).convert("RGB"), pl.get("recorte"), W / H)
            it["modo"] = "still"
            if pl["tipo"] in ("animar", "fala"):
                takes = estado["videos"].get(pl["id"], {}).get("takes", [])
                escolha = [tk for tk in takes if tk["n"] == pl.get("take", 1)] or takes[:1]
                if escolha:
                    it["modo"], it["frames"], it["fps"] = "video", escolha[0]["frames"], escolha[0]["fps"]
                elif tem_manual:
                    # take gerado fora da fila (ex.: ComfyUI no RunPod) e salvo com o nome que a fila usaria
                    it["frames"], it["fps"] = ler_mp4(manual)
                    it["modo"] = "video"
                    log(f'montar: {pl["id"]} usa o take que já estava em takes/ ({manual.name})')
                else:
                    it["tag"] = "sem vídeo ainda (quadro parado)"
        itens.append(it)
        t += d
    total = t
    # áudio
    mix = np.zeros(int(total * SR) + SR, np.float32)
    legendas = []
    for it in itens:
        for t0, pid, i, f in it["falas"]:
            v = estado["vozes"].get(f"{pid}-{i + 1}")
            dur = v["dur"] if v else 2.0
            if v:
                a = ler_audio(v["arquivo"]) * f.get("volume", 1.0)
                s = int(t0 * SR)
                mix[s:s + len(a)] += a[: len(mix) - s]
            if f.get("legenda"):
                legendas.append((t0, t0 + max(dur + 0.5, 1.5), f["legenda"]))
    legendas.sort()
    legendas = [(a, min(b, legendas[i + 1][0]) if i + 1 < len(legendas) else b, txt) for i, (a, b, txt) in enumerate(legendas)]
    mix = mix[: int(total * SR)]
    pico = np.abs(mix).max() if len(mix) else 0
    if pico > 0.98:
        mix *= 0.98 / pico

    cache = {}

    def quadro(tg):
        it = next((x for x in itens if x["ini"] <= tg < x["ini"] + x["dur"]), itens[-1])
        tl = tg - it["ini"]
        pl = it["pl"]
        if it["modo"] == "preto":
            im = Image.new("RGB", (W, H), "black")
            if pl.get("texto"):
                escrever(im, pl["texto"], H // 2, 56, "centro")
        elif it["modo"] == "falta":
            im = Image.new("RGB", (W, H), (38, 40, 48))
            escrever(im, it["tag"], H // 2, 40, "centro", negrito=False)
        elif it["modo"] == "video":
            idx = min(int(tl * it["fps"]), len(it["frames"]) - 1)
            f = it["frames"][idx]
            chave = id(f) if isinstance(f, Image.Image) else f
            if chave not in cache:
                cache.clear()
                cache[chave] = cobrir((f if isinstance(f, Image.Image) else Image.open(f)).convert("RGB"))
            im = cache[chave].copy()
        else:
            s = it["still"]
            z = 1 + 0.035 * (tl / max(it["dur"], 0.1))
            sw, sh = s.size
            bw, bh = sw / z, sh / z
            im = cobrir(s, ((sw - bw) / 2, (sh - bh) / 2, (sw + bw) / 2, (sh + bh) / 2))
        if pl.get("texto_tela") and it["modo"] != "preto":
            escrever(im, pl["texto_tela"], 150, 38, "topo")
        for a, b, txt in legendas:
            if a <= tg < b:
                escrever(im, txt, H - 170, 42)
        if it["tag"] and it["modo"] == "still":
            ImageDraw.Draw(im).text((24, 24), it["tag"], font=fonte(26, False), fill=(255, 220, 120), stroke_width=3, stroke_fill="black")
        return im

    out = saida / f"{nome}.mp4"
    n = int(total * FPS)
    log(f"montar: {len(itens)} cortes, {total:.1f} s -> {out}")
    gravar_mp4(out, (quadro(i / FPS) for i in range(n)), FPS, (W, H), mix)
    linha = [{"id": it["pl"]["id"], "inicio": round(it["ini"], 2), "dur": round(it["dur"], 2), "modo": it["modo"]} for it in itens]
    json.dump(linha, open(saida / f"{nome}-linha-do-tempo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("montar: pronto")
    return out


def main():
    global LOG
    ap = argparse.ArgumentParser()
    ap.add_argument("planos")
    ap.add_argument("etapa", choices=["vozes", "videos", "montar", "tudo"])
    ap.add_argument("--so", help="ids separados por vírgula, ex.: 03,04")
    ap.add_argument("--takes", type=int)
    ap.add_argument("--refazer", action="store_true")
    a = ap.parse_args()
    cfg, saida, estado, est = carregar(a.planos)
    LOG = saida / "fila.log"
    so = [x.strip() for x in a.so.split(",")] if a.so else None
    planos = [pl for pl in cfg["planos"] if not so or pl["id"] in so]
    takes = a.takes or cfg.get("takes", 2)
    log(f'=== {cfg["episodio"]} · {a.etapa} · {len(planos)} planos · {takes} take(s)')
    if a.etapa in ("vozes", "videos", "tudo"):
        gerar_vozes(cfg, saida, estado, est, planos, a.refazer)
    if a.etapa in ("videos", "tudo"):
        gerar_videos(cfg, saida, estado, est, planos, takes, a.refazer)
    if a.etapa in ("montar", "tudo"):
        nome = f'{cfg["episodio"]}-rascunho' + (f'-{"-".join(so)}' if so else "")
        montar(cfg, saida, estado, planos, nome)


if __name__ == "__main__":
    main()
