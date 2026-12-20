# AGENTS.md: animacao/

Guia pra qualquer agente que trabalhe nesta pasta (Claude Code, Codex e outros). O Codex lê este arquivo sozinho ao abrir a pasta; o Claude Code chega aqui pelo `CLAUDE.md` ao lado.

Este arquivo diz **onde estão as coisas e o que não pode acontecer**. As regras de cada assunto ficam nos READMEs que ele aponta: leia o README antes de agir, em vez de confiar num resumo daqui.

## Leia antes de escrever

1. `../AGENTS.md`: o manual do cérebro inteiro.
2. `README.md` (desta pasta): o mapa do estúdio, a tabela de projetos e a de ferramentas.
3. `PRODUCAO.md`: o flow de produção, com a ordem das etapas, a ferramenta de cada uma e onde cada coisa é salva.
4. O `README.md` do projeto ou da ferramenta em que você vai mexer.

## Regras que valem pra todo agente

- **Mídia nunca vai pro git.** Imagem, vídeo e áudio de um projeto vão em `projetos/<slug>/gerados/`. Nunca use `git add -A` nem `git add .` aqui. Antes de commitar, rode `git status` e confira que só tem texto.
- **Pasta nova só com o ok da pessoa.** Projeto novo é a exceção: `projetos/<slug>/` com `README.md` e uma linha na tabela do `README.md` desta pasta.
- **Nomes que os workflows esperam não mudam.** Os workflows da fila chamam os modelos e as vozes pelo nome do arquivo (lista em `../_system/setup/modelos.json`). Renomear um modelo, um quadro aprovado ou uma voz fixa quebra a fila.
- **Não mexa no ComfyUI aberto da pessoa.** Ele roda em `http://127.0.0.1:8188`. Pra testar, suba outra cópia numa porta separada (ex.: 8199) e desligue ao terminar. Nunca feche o dela.
- **Gasto de crédito** (kie.ai, Higgsfield, render em nuvem) só com o preço passado e o ok.
- **Personagens menores de idade:** nunca sexualizar. O prompt negativo fixo da lista de planos fica sempre.
- **Nunca clonar voz ou rosto de pessoa real** sem autorização dela.

## Skills

| Pra quê | Skill |
|---|---|
| Produzir um episódio no ComfyUI local (fila, vozes, lip sync, rascunho) | `producao-local` |
| Montagem final no HyperFrames | `hyperframes` (comandos em `hyperframes-cli`) |
| Instalar ou consertar as dependências da animação | `configurar` (só a parte da animação) |

## Ao terminar

- Registre no `../log.md`: `## [AAAA-MM-DD] update | Título`, depois `- Agent: <seu nome>`.
- Mudou o status de um projeto? Atualize a tabela do `README.md` desta pasta.
