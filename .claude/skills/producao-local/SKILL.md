---
name: producao-local
description: Produz um episódio ou curta de animação no próprio PC (ComfyUI, sem pagar crédito por take), da lista de planos até o rascunho montado com voz e legenda. Use quando pedirem "roda a fila do ep. X", "gera os vídeos do episódio", "produz o episódio local", "fila noturna", "monta o rascunho", "refaz o plano 06", "mais um take do 03", ou quiserem criar a lista de planos de um episódio novo. Não use pra gerar em serviço pago (Kling, Veo e outros) nem pra montagem final no HyperFrames (essa vem depois do rascunho, skill hyperframes).
argument-hint: [projeto e episódio, ex.: exemplo-curta ep01] [etapa ou planos]
---

# Produção local (fila do episódio)

Tudo o que importa está no playbook. Leia antes de rodar, porque modelos, tempos e regras mudam lá e não aqui:

- **[animacao/ferramentas/producao-local/README.md](../../../animacao/ferramentas/producao-local/README.md)**: etapas, regras de cada plano, formato da lista de planos, voz e o comando da fila.
- **[animacao/PRODUCAO.md](../../../animacao/PRODUCAO.md)**: o flow inteiro do estúdio. Esta skill cobre as etapas 6 a 9 (quadros, vídeo, voz e lip sync, rascunho). Câmera (motion guide) vem antes; montagem no HyperFrames vem depois.
- `animacao/ferramentas/producao-local/maquina.json`: o Python do ComfyUI (`comfy_python`) e as pastas desta máquina. Se não existir, a máquina não foi configurada: rode a parte de animação da skill `configurar`.
- A ficha de vozes do projeto (ex.: `animacao/projetos/<slug>/vozes.md`) diz qual referência e estilo cada personagem usa.

## Passos

1. **Ache a lista de planos** do episódio (`animacao/projetos/<slug>/<ep>-planos.json`). Se não existir, monte a partir do roteiro, no formato do playbook, e mostre antes de rodar a fila inteira.
2. **Confira o ComfyUI** (`comfy_api` do `maquina.json` + `/system_stats`). Se não responder, peça pra abrir o ComfyUI Desktop. Não rode dois jobs de GPU ao mesmo tempo.
3. **Rode a fila em segundo plano**, com o comando do playbook e o `comfy_python` do `maquina.json`. Pra testar uma mudança, use `--so` com poucos planos e `--takes 1`. A fila retoma de onde parou, então pode rodar de novo sem medo.
4. **Confira o resultado** antes de dizer que está pronto: leia `<saida>/fila.log`, veja os quadros dos takes novos e o rascunho, e diga o que falhou ou ficou estranho.
5. **Mostre** o rascunho e os takes novos. A pessoa escolhe o take (campo `"take"` do plano) e aprova vozes novas. Personagem novo ganha voz pela receita da seção "Voz" do playbook e fica marcado como provisório até a pessoa ouvir.
6. **Registre** no `log.md` o que rodou, os tempos e o que falta.

## Limites

- Personagens menores de idade: o negativo fixo da lista de planos fica sempre. Nada de sexualizar. Nunca clonar voz ou rosto de pessoa real.
- Plano sem quadro é pulado e aparece como cartão cinza no rascunho.
- Mídia gerada fica só em `gerados/` do projeto (fora do git): o ComfyUI salva em `animacao/projetos/`.
