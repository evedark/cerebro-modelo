# Cérebro modelo

Um segundo cérebro pra trabalhar junto com o Claude Code: uma pasta de arquivos de texto (Markdown) onde ficam o que você sabe, o que está fazendo e como você trabalha. O Claude lê essa pasta antes de responder e escreve nela quando você pede.

Vem com um **estúdio de animação** pronto (`animacao/`): o passo a passo de uma produção, da ideia ao episódio montado, e as ferramentas pra gerar imagem, vídeo, voz e lip sync no seu próprio PC, sem pagar crédito por tentativa.

## Como instalar

1. Instale o [Claude Code](https://claude.com/claude-code) (app de desktop ou terminal) e o [Git](https://git-scm.com/downloads).
2. Baixe esta pasta (botão **Code → Download ZIP** no GitHub, ou `git clone`) e coloque onde quiser. Uma pasta do Google Drive ou do OneDrive funciona e deixa o cérebro nos seus outros computadores.
3. Abra a pasta no Claude Code e escreva: **instala**.

Antes, leia o **`START_HERE.txt`**: explica em 5 minutos o que a pasta faz, o que precisa de computador e como usar o RunPod se você não tiver placa de vídeo.

O Claude começa com umas perguntas (nome do cérebro, o que você faz, em que áreas trabalha, se vai usar a animação e em que computador) e depois monta tudo sozinho: pastas, manual, contexto e, se você quiser, as dependências da animação. Ele pede sua confirmação antes de qualquer download grande ou instalação.

## O que tem aqui

| Pasta | O que é |
|---|---|
| `contexto/` | Quem você é, o que faz, como gosta de trabalhar. O Claude lê no começo de toda conversa |
| `wiki/` | O que você aprende: conhecimento organizado, playbooks (passo a passo), notas de vídeos e posts |
| `animacao/` | Estúdio de animação: projetos, ferramentas e o flow de produção (`animacao/PRODUCAO.md`) |
| `gerados/` | Imagem, vídeo e PDF soltos. Fica fora do git |
| `arquivo/` | O que foi entregue ou abandonado. Nada é apagado, vem pra cá |
| `_system/` | Scripts e regras que o Claude usa |
| pastas das suas áreas | Criadas na instalação, conforme o que você faz |

Os manuais ficam na raiz: `AGENTS.md` (as regras do cérebro, pra qualquer agente) e `CLAUDE.md` (o que é só do Claude Code). O `index.md` é o catálogo e o `log.md` é o diário do que foi feito.

## Animação: o que você vai precisar

- **Pra roteiro, storyboard, câmera (motion guide) e montagem (HyperFrames):** qualquer computador com Windows ou Mac.
- **Pra gerar vídeo e lip sync no próprio PC (ComfyUI):** Windows com placa NVIDIA de **12 GB de VRAM ou mais**, 32 GB de RAM e uns **60 a 90 GB livres** num SSD pros modelos. Sem isso, alugue a placa por hora no **RunPod** (passo a passo no `START_HERE.txt`) ou gere o vídeo num serviço pago.

Tudo é instalado pela conversa de instalação. O que ela faz está em `.claude/skills/configurar/SKILL.md`, se você quiser ler antes.

## Créditos

As ferramentas de terceiros não vêm dentro desta pasta. A instalação baixa cada uma da fonte original:

- [cpp-motion-guide](https://github.com/cth9191/cpp-motion-guide) (MIT), o motion guide em C++.
- [HyperFrames](https://hyperframes.heygen.com), pela própria ferramenta (`npx hyperframes`).
- [ComfyUI](https://www.comfy.org) e o nó [ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF).
- [Irodori-TTS](https://github.com/Aratako/Irodori-TTS) (MIT), opcional, pra voz em japonês.
- Os modelos vêm do Hugging Face, cada um com a própria licença. A lista está em `_system/setup/modelos.json`.
