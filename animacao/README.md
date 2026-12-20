---
title: "Animação"
tipo: estudio-de-producao
criado: 2026-12-20
---

# Animação

O estúdio de animação. Cada projeto (curta, novela, série, personagem) tem uma pasta com tudo dentro: roteiro, storyboard, prompts, elenco e a mídia gerada. As ferramentas que produzem e o material de apoio ficam em pastas separadas.

**Como um projeto sai do papel, etapa por etapa, e qual ferramenta faz cada coisa:** [[animacao/PRODUCAO|PRODUCAO.md]].

```
animacao/
  PRODUCAO.md             o flow de produção (comece por aqui)
  projetos/<slug>/        um projeto: README.md, roteiro, storyboard, lista de planos
    gerados/              imagens, vídeos, vozes e takes desse projeto (fora do git)
    montagem/<ep>/        projeto do HyperFrames da montagem final (texto no git, mídia fora)
  ferramentas/
    producao-local/       fila do ComfyUI: quadro, vídeo, voz e lip sync no próprio PC
    motion-guide/         greybox em C++: testa câmera e cortes antes de gerar o vídeo (no lugar do Blender)
    hyperframes/          como fazer a montagem final no HyperFrames
  apoio/                  referências, LUTs, guias e prompts de terceiros
```

## Regras

- **Agentes:** antes de mexer aqui, leiam o [[animacao/AGENTS|AGENTS.md]] desta pasta.
- **Projeto novo:** crie `projetos/<slug>/` com um `README.md` (premissa, elenco, status) e acrescente uma linha na tabela abaixo. A mídia vai em `projetos/<slug>/gerados/`.
- **Mídia nunca entra no git.** O `.gitignore` já ignora `projetos/*/gerados/` e imagens e vídeos soltos em `projetos/`.
- **O ComfyUI salva em `animacao/projetos/`** (a instalação configura isso). No nó de salvar, comece o nome com o projeto, por exemplo `meu-curta/gerados/ep01/plano-05`, e o arquivo cai na pasta certa. O que sair com o nome padrão (`ComfyUI_00001.png`) cai solto em `projetos/`: mova pro projeto ou apague.

## Projetos

| Projeto | O que é | Status |
|---|---|---|
| [[animacao/projetos/exemplo-curta/README\|Exemplo: A Última Plataforma]] | Curta de exemplo de 15 s, pra ver a organização e testar a instalação. | Exemplo. Pode apagar. |

## Ferramentas

| Ferramenta | Pra quê | Como rodar |
|---|---|---|
| [[animacao/ferramentas/producao-local/README\|Produção local]] | Episódio inteiro no ComfyUI, sem pagar crédito por take: quadro, vídeo, voz fixa, lip sync e rascunho montado. | `fila.py <lista-de-planos> tudo`, com o Python do ComfyUI. Skill `producao-local`. |
| [[animacao/ferramentas/motion-guide/LEIA-ME\|Motion guide]] | Greybox em C++: monta a cena com formas simples e gera um MP4 pra testar câmera, lente e cortes. O MP4 vai como referência de movimento pro modelo de vídeo. | `render.cmd <cena>` no Windows, `python3 mac_guide.py <cena>` no Mac. |
| [[animacao/ferramentas/hyperframes/README\|HyperFrames]] | Montagem final: takes escolhidos, títulos, legenda, música, efeitos e render do MP4. | `npx hyperframes init projetos/<slug>/montagem/<ep> --skip-skills`. Skill `hyperframes`. |
