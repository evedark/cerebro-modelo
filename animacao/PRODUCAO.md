---
title: "Flow de produção do estúdio de animação"
tipo: playbook
criado: 2026-12-20
---

# Flow de produção

O caminho de uma ideia até o episódio pronto: a ordem das etapas, qual ferramenta faz cada uma, onde o resultado é salvo e onde estão as regras. Esta página **só aponta**: as regras de cada ferramenta ficam no README dela, pra serem mudadas num lugar só.

Vale pra qualquer projeto de `projetos/<slug>/` (curta, novela, série, personagem). Nos caminhos, o exemplo é o projeto `exemplo-curta`, episódio `ep01`.

## Visão geral

```
1 Ideia ─ 2 Roteiro ─ 3 Storyboard e lista de planos ─ 4 Elenco e cenários
   └─ 5 Câmera (motion guide) ─ 6 Quadros ─ 7 Vídeo ─ 8 Voz e lip sync
         └─ 9 Rascunho (fila) ─ 10 Montagem (HyperFrames) ─ 11 Entrega
```

Da 4 em diante, as etapas se sobrepõem: dá pra montar o elenco enquanto o storyboard ainda muda, e o rascunho começa assim que existem os primeiros takes. **Tudo que gasta crédito (serviços pagos de imagem e vídeo, render em nuvem) só roda depois de passar o preço e ter o ok.**

## As etapas

| # | Etapa | Ferramenta padrão | Alternativa | Sai em | Regras em |
|---|---|---|---|---|---|
| 1 | **Ideia e plano** | conversa com o Claude: premissa, público, formato, duração | skill `grilling`, pra testar a ideia | `projetos/<slug>/README.md` (premissa, elenco, status) + linha na tabela do [[animacao/README]] | [[animacao/README]] |
| 2 | **Roteiro** | Claude, cena a cena, com tempo de cada plano | — | `roteiro.md` (ou `<ep>-roteiro.md` numa série) | — |
| 3 | **Storyboard e lista de planos** | Claude: um plano por linha, com quadro, duração, movimento e fala | — | `<ep>-storyboard.md` e `<ep>-planos.json` (a lista que a fila lê) | [[animacao/ferramentas/producao-local/README]], seção "Formato da lista de planos" |
| 4 | **Elenco e cenários** (folha de cada personagem, locações vazias) | **local:** Animagine XL no ComfyUI (anime), de graça | ChatGPT, Midjourney ou outro serviço pago | `gerados/personagens/`, `gerados/cenarios/`. O aprovado vai pro README do projeto | README do projeto |
| 5 | **Câmera** (previz: enquadramento, lente, movimento, tempo dos cortes) | **motion guide em C++**, no lugar do Blender | Blender, se você já usa | MP4 do greybox em `gerados/<ep>/previz/<plano>.mp4` | [[animacao/ferramentas/motion-guide/LEIA-ME]] e o `WORKFLOW.md` de lá |
| 6 | **Quadros** (a primeira imagem de cada plano) | quadro aprovado da etapa 4, recortado | Animagine XL no ComfyUI, ou um serviço pago | `gerados/<ep>/` (a pasta `quadros` da lista de planos) | [[animacao/ferramentas/producao-local/README]] |
| 7 | **Vídeo** | **local:** Wan 2.2 I2V no ComfyUI, pela fila (de graça) | **sem placa:** o mesmo workflow no ComfyUI do RunPod, plano por plano (`START_HERE.txt`); **pago:** Kling, Seedance, Veo e outros, com o MP4 da etapa 5 como referência de movimento | `gerados/<ep>/local/takes/` (local) ou `gerados/<ep>/takes-pagos/` | [[animacao/ferramentas/producao-local/README]] |
| 8 | **Voz e lip sync** | Irodori-TTS (japonês) com voz fixa + InfiniteTalk, pela fila | voz gravada ou de outro serviço, posta como `.wav`; S2V (lip sync mais rápido) | `gerados/<ep>/local/falas/` e `takes/` | vozes: `projetos/<slug>/vozes.md`; lip sync: [[animacao/ferramentas/producao-local/README]] |
| 9 | **Rascunho** (todos os planos no tempo certo, com fala e legenda) | `fila.py ... tudo`, skill `producao-local` | — | `gerados/<ep>/local/<ep>-rascunho.mp4` + linha do tempo em JSON | [[animacao/ferramentas/producao-local/README]] |
| 10 | **Montagem final** (takes escolhidos, títulos, legenda, música, efeitos, cor) | **HyperFrames** (`npx hyperframes`), skill `hyperframes` | — | projeto em `projetos/<slug>/montagem/<ep>/`, render em `gerados/<ep>/final/` | [[animacao/ferramentas/hyperframes/README]] |
| 11 | **Entrega** (resolução final, fluidez, cor) | ainda não montado: upscale (SeedVR2) e interpolação (RIFE) | LUTs em `apoio/` | `gerados/<ep>/final/` | [[animacao/ferramentas/producao-local/README]], seção "Falta" |

## Decisões que valem pra todo projeto

- **Câmera é no motion guide.** Mande um plano pra etapa 5 quando a câmera precisa fazer algo exato, quando a ordem das ações importa ou quando explicar em palavras demora mais que mostrar. O resto vai direto pra etapa 7.
- **Uma pasta só pra mídia:** o ComfyUI salva em `animacao/projetos/`, e tudo de um projeto mora em `projetos/<slug>/gerados/`. Nada de mídia em Downloads ou na pasta de uma ferramenta.
- **O quadro aprovado é sempre a primeira imagem do vídeo.** O vídeo anima, não redesenha o rosto.
- **A pessoa escolhe:** voz nova, take de cada plano e qualquer gasto de crédito. O agente propõe e espera.

## Cenas do motion guide

As cenas ficam dentro da ferramenta (`ferramentas/motion-guide/films/<nome>/film.cpp`), porque é lá que o programa procura. Dê o nome `<slug>-<ep>-<plano>` (ex.: `exemplo-curta-ep01-02`) e exporte o MP4 direto pro projeto:

```powershell
animacao\ferramentas\motion-guide\render.cmd --new exemplo-curta-ep01-02
animacao\ferramentas\motion-guide\render.cmd exemplo-curta-ep01-02 --out ..\..\projetos\exemplo-curta\gerados\ep01\previz\02.mp4
```

O `--out` parte da pasta do motion guide (o `render.cmd` entra nela antes de rodar), por isso o `..\..\projetos\`. As pastas que faltam são criadas, e um arquivo que já existe não é sobrescrito: dê outro nome (`02-v2.mp4`). No Windows, use o `render.cmd`, e não o `python guide.py` direto: ele carrega o compilador C++ antes. No Mac, `python3 mac_guide.py <cena>`.

## Mais de um computador

Se você usa o cérebro em dois computadores (ex.: um PC e um notebook), deixe a pasta no Google Drive ou no OneDrive e rode a instalação nos dois. Cada um baixa os próprios modelos, porque eles são grandes demais pra sincronizar, mas os dois salvam no mesmo `animacao/projetos/`: a nuvem leva a mídia e o git leva o texto (roteiros, listas de planos, projetos de montagem).

## Downstream

| Quem usa esta página | O que tira daqui |
|---|---|
| `animacao/AGENTS.md` | aponta pra cá como o mapa da produção |
| `animacao/README.md` | link pro flow |
| `.claude/skills/producao-local/SKILL.md` | etapas 6 a 9 (a fila); a montagem é a etapa 10 |
