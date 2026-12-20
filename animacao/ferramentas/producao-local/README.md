---
title: "Produção local (ComfyUI no próprio PC)"
tipo: playbook-tecnico
criado: 2026-12-20
---

# Produção local (ComfyUI no próprio PC)

Como gerar quadro, vídeo, fala e lip sync no seu PC, sem pagar crédito por take, e montar um rascunho do episódio sozinho. É o miolo do [[animacao/PRODUCAO|flow de produção]] (etapas 6 a 9).

A instalação (skill `configurar`) monta tudo isto. Pra conferir o que já está pronto nesta máquina: `python _system/setup/checar.py`.

## O que precisa

- Windows com placa **NVIDIA de 12 GB de VRAM ou mais**, 32 GB de RAM e uns 60 a 90 GB livres num SSD. Tudo foi feito pra caber em 12 GB, mas no limite: não rode duas coisas ao mesmo tempo.
- **ComfyUI Desktop**, com a pasta de saída em `animacao/projetos/` deste cérebro (assim toda mídia cai dentro do projeto).
- O nó **ComfyUI-GGUF** (os vídeos usam modelos `.gguf`).
- Os **modelos** de `_system/setup/modelos.json`, baixados por `_system/setup/baixar_modelos.py`: pacote `basico` (quadro + vídeo sem fala, ~36 GB), `fala` (lip sync, ~17 GB) e, opcional, `fala-alternativa` (lip sync mais rápido, ~16 GB).
- **Voz (opcional):** o Irodori-TTS, que só fala **japonês**, num ambiente Python separado. Sem ele, a etapa de vozes é pulada e você põe falas gravadas por você ou geradas em outro lugar.
- **Sem essa placa:** alugue uma no RunPod e use o ComfyUI pelo navegador, com os mesmos workflows e modelos (passo a passo no `START_HERE.txt` da raiz, seção "SEM PLACA DE VÍDEO"). A fila não roda com o ComfyUI remoto: gere plano por plano e salve o take em `gerados/<ep>/local/takes/<plano>-t1.mp4`; o `montar` da fila monta o rascunho com eles, sem placa.
- `maquina.json`, nesta pasta: as pastas e os Pythons desta máquina. A instalação cria (com `_system/setup/configurar_comfy.py`); fica fora do git, porque cada máquina tem o seu.

## Etapas e workflows

| Etapa | Modelo | Workflow | Tempo de referência (RTX 4070) |
|---|---|---|---|
| Quadro anime | Animagine XL 4.0 | `workflows/quadro-anime-animagine.json` | ~30 s (832x1216) |
| Plano sem fala | Wan 2.2 I2V A14B GGUF Q4_K_M + Lightning 4 passos | `workflows/video-sem-fala-wan22-i2v.json` | ~5 min pra 5 s (512x640, 16 fps) |
| Fala | Irodori-TTS v5, com a voz fixa de cada personagem | chamado pela fila (ver "Voz") | ~6 s por fala |
| **Plano com fala (lip sync)** | **InfiniteTalk** (Wan 2.1 I2V 480p Q4_K_M + patch InfiniteTalk + lightx2v, 6 passos, 25 fps) | `workflows/fala-lipsync-infinitetalk.json` | ~6 min pra 3,6 s |
| Lip sync rápido | Wan 2.2 S2V Q4_K_M | `workflows/fala-lipsync-s2v-alternativa.json` | ~3,5 min pra 4,8 s |

O **InfiniteTalk** é o lip sync padrão: fecha a boca nas pausas e varia mais o formato da boca, mas leva umas 2,3 vezes mais que o S2V.

## Regras que valem pra todo plano

- **O quadro aprovado entra como primeira imagem.** O vídeo só anima, nunca redesenha o rosto.
- **Lip sync:** de preferência, comece de um quadro com a boca fechada ou neutra. No InfiniteTalk, a boca pode adiantar ~3 quadros (120 ms): confira e, se precisar, atrase o vídeo na montagem.
- **No S2V,** descarte o primeiro quadro, que sai com a cor diferente.
- **No Wan,** `length` precisa ser múltiplo de 4 mais 1 (77, 81, 85…). No InfiniteTalk, `length` ≈ duração da fala × 25 + alguns quadros.
- **Prompt negativo fixo** em todo workflow (começa com `nsfw, ...`). Nunca tire, ainda mais com personagens jovens.

## Rodar um workflow solto

Os JSONs estão no formato da API do ComfyUI. Mude o que precisar (imagem no `LoadImage`, áudio no `LoadAudio`, texto, `length`, semente) e rode, com o ComfyUI aberto, usando o Python do ComfyUI (`comfy_python` no `maquina.json`):

```powershell
<python do ComfyUI> animacao/ferramentas/producao-local/comfy_run.py <workflow.json> <rotulo>
```

`comfy_run.py` envia o workflow, espera terminar e imprime o tempo e o pico de VRAM. A imagem e o áudio precisam estar na pasta de entrada do ComfyUI (`comfy_input` no `maquina.json`). Os quadros saem em `animacao/projetos/<prefixo>`: comece o `filename_prefix` pelo projeto (`meu-curta/gerados/...`).

## Linha de produção (fila do episódio)

`fila.py` roda o episódio inteiro a partir de uma **lista de planos** (`animacao/projetos/<slug>/<ep>-planos.json`). Exemplo: `animacao/projetos/exemplo-curta/ep01-planos.json`. A skill `producao-local` chama esta fila.

```powershell
<python do ComfyUI> animacao/ferramentas/producao-local/fila.py animacao/projetos/exemplo-curta/ep01-planos.json tudo
```

- **Etapas:** `vozes` (Irodori, uma fala por arquivo) → `videos` (Wan ou InfiniteTalk, em 480x832, 9:16) → `montar` (rascunho 720x1280, 24 fps, com as falas no tempo certo e a legenda gravada na imagem). `tudo` roda as três.
- **Opções:** `--so 03,04` roda só esses planos; `--takes N` muda o número de takes; `--refazer` gera de novo o que já existe.
- **Retoma sozinha.** O que já está pronto fica em `<saida>/estado.json` e é pulado. Mudou o texto de uma fala ou o movimento de um plano: só aquilo é refeito. Dá pra parar no meio e rodar de novo.
- **Fila noturna:** rode `tudo` antes de dormir, com o ComfyUI aberto. O log fica em `<saida>/fila.log`.
- **Saída** (em `gerados/`, fora do git): `falas/` (um WAV por fala), `takes/` (um MP4 por take), `frames/` (os PNG de cada take), `<ep>-rascunho.mp4` e a linha do tempo em JSON. A `saida` da lista precisa ficar dentro de `animacao/projetos/`, senão a etapa `videos` para com um aviso.

### Formato da lista de planos

Cabeçalho: `episodio`, `quadros` (pasta dos quadros aprovados), `saida`, `takes`, `estilo_prompt` (vai antes de todo movimento), `negativo` (fixo), `vozes` (por personagem: `ref` e `estilo` padrão). Cada plano:

| Campo | O que é |
|---|---|
| `id`, `dur` | Número do corte e duração no episódio, em segundos |
| `tipo` | `edicao` (quadro parado com zoom lento), `animar` (Wan 2.2 I2V), `fala` (InfiniteTalk, rosto falando) ou `preto` (tela preta com `texto`) |
| `quadro`, `recorte` | Arquivo do quadro e, se precisar, o recorte `[x0, y0, x1, y1]` em fração da imagem. Depois o corte fica em 9:16 pelo centro |
| `movimento` | Prompt de movimento, em inglês |
| `falas` | Lista de `{quem, texto, estilo, legenda, inicio}`. `texto` vai pro TTS; `inicio` é o segundo dentro do plano. No tipo `fala`, a primeira fala move a boca; nos outros, a fala entra por cima (voz fora de quadro) |
| `texto_tela` | Texto na tela (ex.: nome da personagem, notificação) |
| `take` | Qual take entra no rascunho (padrão: 1) |
| `se_faltar` | `estender`: sem o quadro, o plano anterior segura a imagem |

Plano de fala mais longo que `dur` cresce até caber a fala. Plano sem quadro é pulado na geração e vira cartão cinza no rascunho. Plano sem vídeo ainda entra como quadro parado, com um aviso no canto.

## Voz

O Irodori-TTS cria uma voz a partir de uma descrição e depois fala sempre com ela, usando um áudio de referência fixo. **Só fala japonês:** o `texto` da fala vai em japonês e a `legenda`, na sua língua. Exemplo de ficha: `animacao/projetos/exemplo-curta/vozes.md`.

- Instalação (opcional, feita pela skill `configurar`): clone de `https://github.com/Aratako/Irodori-TTS` e `uv sync --extra cu128` dentro dele, que cria um ambiente Python separado (o ComfyUI usa outra versão do torch). O caminho vai no `maquina.json` (`tts_dir`, `tts_python`).
- A fila chama o `infer.py` dele com `--hf-checkpoint Aratako/Irodori-TTS-v5-Small`, a referência da personagem (`vozes.<quem>.ref` na lista de planos) e o estilo. O modelo baixa sozinho na primeira fala, pra pasta `hf_home` do `maquina.json`.
- **Criar a referência de uma personagem nova:** rode o `infer.py` com a descrição da voz em `--voice-caption` (sem `--ref-wav`) e `--num-candidates 4`, escolha uma e salve como `gerados/vozes/<personagem>-ref.wav`. A partir daí toda fala usa só essa referência: nunca passe `--voice-caption` junto com `--ref-wav`.
- Nunca copie a voz de uma pessoa real sem autorização dela.

Quer voz em português ou inglês? Grave ou gere a fala em outro lugar, salve como WAV em `gerados/<ep>/local/falas/<plano>-<n>.wav` (o mesmo nome que a fila usaria) e rode a fila: ela usa o arquivo que já está lá.

## Falta

- [ ] Upscale (SeedVR2) e interpolação de quadros (RIFE) na entrega.
- [ ] Música e efeitos sonoros gerados localmente.
- [ ] LoRA de personagem, se os quadros passarem a ser gerados no PC com o mesmo rosto sempre.

## Downstream

| Quem usa esta página | O que tira daqui |
|---|---|
| `.claude/skills/producao-local/SKILL.md` | Comando da fila, etapas, formato da lista de planos, regras de cada plano |
| `fila.py` (nesta pasta) | Implementa as etapas e o formato desta página: mudou aqui, mude lá |
| `animacao/projetos/exemplo-curta/ep01-planos.json` | Formato da lista de planos |
