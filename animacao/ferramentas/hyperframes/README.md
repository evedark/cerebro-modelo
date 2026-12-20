---
title: "HyperFrames na animação (montagem final)"
tipo: ferramenta
criado: 2026-12-20
---

# HyperFrames na animação

O HyperFrames monta o episódio final: junta os takes aprovados com títulos, legendas, música, efeitos e cartões, e renderiza o MP4. É vídeo feito de HTML, que o programa abre num navegador e transforma em vídeo. É a etapa 10 do [[animacao/PRODUCAO|flow de produção]].

O programa não fica instalado no cérebro: ele roda pelo `npx hyperframes` e precisa de **Node 22+** e **FFmpeg** (a instalação cuida dos dois). As skills dele vão pra `.claude/skills/` na instalação.

## Onde fica cada coisa

| O quê | Onde |
|---|---|
| Projeto de montagem de um episódio | `animacao/projetos/<slug>/montagem/<ep>/` (ex.: `exemplo-curta/montagem/ep01/`) |
| Mídia que a montagem usa (takes, falas, música) | `montagem/<ep>/assets/`, copiada de `gerados/`. O HyperFrames só lê arquivos de dentro da pasta do projeto |
| Render final | `animacao/projetos/<slug>/gerados/<ep>/final/<ep>-vN.mp4` |
| Como trabalhar (contrato, checagens, render) | as skills, abaixo. As regras ficam nelas |

O texto do projeto (`index.html`, `compositions/`, `BRIEF.md`, `STORYBOARD.md`) entra no git. A mídia e as pastas de trabalho (`assets/`, `.hyperframes/`, `node_modules/`, renders) ficam fora, pelo `.gitignore` da raiz.

## Começar a montagem de um episódio

```powershell
npx hyperframes init "animacao/projetos/exemplo-curta/montagem/ep01" --skip-skills
```

Use `--skip-skills`: as skills já estão em `.claude/skills/`, e sem a opção o `init` copia outra versão delas pra dentro do projeto. O `init` também cria um `AGENTS.md` e um `CLAUDE.md` próprios do HyperFrames; pode deixar.

Ponto de partida: a linha do tempo que a fila já gera (`gerados/<ep>/local/<ep>-rascunho-linha-do-tempo.json`, com o início e a duração de cada plano) e os takes escolhidos (campo `"take"` da lista de planos). Formato vertical 9:16, como a lista de planos.

## Skills (em `.claude/skills/`)

| Pra quê | Skill |
|---|---|
| Ler primeiro: contrato, ciclo de trabalho, render. Em `references/`: movimento, som, legenda, visual, storyboard, revisão | `hyperframes` |
| Comandos (`init`, `check`, `snapshot`, `preview`, `render`) | `hyperframes-cli` |
| Blocos prontos (transições, overlays) | `hyperframes-registry` |
| Música, efeitos, legendas, cor | `media-use` |
| Refazer um vídeo de referência como projeto editável | `reverse-any-video` |

## Cuidado

- **Render em nuvem e `publish` gastam crédito ou publicam.** Só com o ok. O render local (`npx hyperframes render`) é de graça.
- **Atualizar as skills:** rode `python _system/setup/skills_hyperframes.py` de novo. Ele atualiza a cópia do HyperFrames e copia pra `.claude/skills/` deste cérebro.
