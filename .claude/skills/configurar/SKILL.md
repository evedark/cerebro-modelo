---
name: configurar
description: Instala e personaliza este cérebro na primeira vez: começa com perguntas (nome, quem é a pessoa, o que faz, áreas de trabalho, idioma, se vai usar a animação e em que computador), monta pastas, manual e contexto a partir das respostas e, se a pessoa quiser, instala tudo da animação (ComfyUI, modelos, motion guide, HyperFrames, voz). Use sempre que `_system/configurado.json` não existir, ou quando pedirem "instala", "configura", "setup", "configura a animação neste computador", "instala a animação no notebook", "conserta a instalação". Rodar de novo numa máquina nova faz só a parte da máquina.
---

# Configurar o cérebro

Você está instalando um cérebro novo pra alguém que talvez nunca tenha usado o Claude Code. Fale simples, em português (ou no idioma que a pessoa escolher), explique o que cada passo faz em uma frase e **faça você mesmo** tudo o que der: a pessoa só decide, clica nos instaladores e faz login.

Antes de começar, confira `_system/configurado.json`:
- **Não existe:** instalação completa (partes 1, 2 e 3).
- **Existe** (o cérebro já foi configurado, talvez em outro computador): pergunte se é um computador novo (só a parte 3), se quer mudar as respostas (parte 1 e 2 de novo) ou se quer consertar algo (rode `python _system/setup/checar.py` e siga o que faltar).

Regras durante toda a instalação:
- **Pergunte antes de instalar programa, baixar coisa grande ou mudar configuração.** Diga o nome, o tamanho e de onde vem. Uma aprovação vale pro passo que você descreveu, não pros próximos.
- **Senha, login, janela do Windows pedindo permissão (UAC) e termos de uso são da pessoa.** Diga o que vai aparecer e espere ela fazer.
- **Nada da pessoa sai do computador:** nome, e-mail e respostas ficam só nos arquivos do cérebro.
- Um passo que falhar: tente consertar (até 2 tentativas diferentes), depois explique o erro em uma frase e siga pro próximo. No fim, diga o que ficou faltando.
- Comandos de terminal rodam da raiz do cérebro.

## Parte 1: perguntas

Use a ferramenta de perguntas (AskUserQuestion) quando houver opções; para respostas livres, pergunte no chat. Faça em blocos curtos, no máximo 3 perguntas por vez, e espere a resposta antes do próximo bloco.

**Bloco A, quem é:**
1. Como você quer chamar este cérebro? (o nome que aparece nos manuais; ex.: "Cérebro da Ana", "Estúdio Norte")
2. Como devo te chamar?
3. O que você faz? Conte em 2 ou 3 frases: trabalho, projetos, o que quer organizar aqui.

**Bloco B, como trabalha** (proponha opções a partir do que a pessoa respondeu no bloco A):
4. Em que áreas você quer dividir o cérebro? Cada área vira uma pasta na raiz (ex.: `clientes/`, `conteudo/`, `estudos/`, `pessoal/`). Sugira 2 a 4 com base no bloco A; a animação já tem a dela. Use nomes curtos, minúsculos, com hífen.
5. Em que idioma e com que tom você quer as respostas? (ex.: português, direto; inglês; mais explicado, passo a passo)
6. Você também usa o Codex (da OpenAI)? Se sim, o cérebro mantém uma cópia das skills pra ele.

**Bloco C, animação:**
7. Você vai usar o estúdio de animação? O quê, mais ou menos? (anime, curta, série, clipes, personagem pra redes)
8. Neste computador: rode `python _system/setup/checar.py` e mostre o que achou (placa de vídeo, memória, Node, FFmpeg). Pergunte se é aqui que ela vai gerar vídeo, e em que disco ficam os modelos (60 a 90 GB; de preferência um SSD com espaço; pode ser um HD externo rápido).
9. Que partes ela quer instalar agora? Mostre o tamanho de cada uma:
   - **Básico** (sempre, se for usar animação): motion guide (câmera), HyperFrames (montagem), Node, FFmpeg. Leve.
   - **Gerar vídeo no PC** (só Windows com NVIDIA de 12 GB ou mais): ComfyUI + pacote `basico` de modelos (~36 GB).
   - **Lip sync** (personagem falando): pacote `fala` (~17 GB). Precisa do anterior.
   - **Lip sync rápido**, opcional: pacote `fala-alternativa` (~16 GB).
   - **Voz em japonês** (Irodori-TTS), opcional: ~6 GB.

   Sem NVIDIA de 12 GB (ou no Mac): instale só o básico e ofereça o **RunPod** (placa alugada por hora, ComfyUI no navegador): explique em 3 linhas com a seção "SEM PLACA DE VÍDEO" do `START_HERE.txt` (custo por hora, volume mensal, desligar a máquina ao terminar) e anote `"video": "runpod"` na máquina do `configurado.json`. A outra opção é gerar o vídeo num serviço pago; o resto do flow é igual nos dois casos.

## Parte 2: personalizar

Com as respostas:

1. **`AGENTS.md`**: troque os marcadores. `{{NOME_CEREBRO}}` (resposta 1), `{{NOME}}` (2), `{{RESUMO_PESSOA}}` (um parágrafo curto a partir da 3), `{{ESTILO}}` (lista curta a partir da 5), `{{MAPA_AREAS}}` (uma linha por área da resposta 4, no formato das outras linhas do mapa, ex.: `├── clientes/      um cliente por pasta: ficha, propostas, entregas`). Confira que não sobrou nenhum `{{`.
2. **`contexto/`**: crie `sobre-mim.md`, `trabalho.md` e `preferencias.md` com o que ela contou, no formato de `_system/wiki-schema.md` (frontmatter + seções curtas). Escreva só o que ela disse; o que não sabe, deixe uma linha "a preencher".
3. **Pastas das áreas**: crie cada uma com um `README.md` de 3 a 6 linhas (pra que serve, o que vai dentro, como organizar), e acrescente cada uma no `index.md`.
4. **`README.md` da raiz**: troque o título "Cérebro modelo" pelo nome do cérebro e o primeiro parágrafo por uma frase sobre ela. Mantenha o resto.
5. **Codex** (resposta 6 = sim): rode `node _system/sync-agent-skills.mjs`. Se não, pule.
6. **Git**: se a pasta não é um repositório (`git rev-parse` falha), rode `git init` e faça o primeiro commit com o que existe (nunca mídia, o `.gitignore` já cuida). Se ela baixou com `git clone` deste modelo, o `origin` aponta pro modelo: diga que, pra guardar no GitHub dela, é preciso criar um repositório **privado** e trocar o `origin`. Ofereça fazer isso, mas não envie nada sem ela pedir.
7. **`_system/configurado.json`**:
   ```json
   {"nome": "<nome do cérebro>", "configurado": "AAAA-MM-DD", "areas": ["..."], "animacao": true, "maquinas": [{"nome": "<nome do computador>", "partes": ["basico", "video", "fala"], "data": "AAAA-MM-DD"}]}
   ```
   Ele fica fora do git (cada cópia tem o seu). O nome do computador sai de `hostname`.
8. **`log.md`**: uma entrada `## [AAAA-MM-DD] update | Instalação`, com `- Agent: claude-code` e o que foi criado.

Não renomeie a pasta do cérebro com ela aberta. Se ela quiser outro nome de pasta, diga como fazer no fim: fechar o Claude Code, renomear a pasta e abrir de novo.

## Parte 3: instalar a animação

Siga só as partes que ela escolheu na pergunta 9. Pra entender cada ferramenta: `animacao/PRODUCAO.md`. No Windows, use `winget` pra instalar programas (a pessoa aprova a janela do Windows). Depois de instalar Node, Git, Python ou FFmpeg, o terminal desta sessão pode não enxergar o programa novo: use o caminho completo ou abra um terminal novo com `run_in_terminal`, se tiver.

### 3.1 Básico (todo mundo que vai usar animação)

1. **Programas que faltarem** no `checar.py`:
   - Windows: `winget install --id Git.Git -e`, `winget install --id OpenJS.NodeJS.LTS -e`, `winget install --id Gyan.FFmpeg -e`, `winget install --id Python.Python.3.12 -e`.
   - Mac: Homebrew (`https://brew.sh`) e depois `brew install git node ffmpeg python`.
2. **Motion guide** (câmera):
   - Windows: precisa do compilador C++. Se o `checar.py` não achou, instale o Build Tools (~3 GB): `winget install --id Microsoft.VisualStudio.2022.BuildTools -e --override "--wait --passive --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"`.
   - Mac: `xcode-select --install`.
   - Baixe: `python _system/setup/baixar_motion_guide.py`.
   - Teste: Windows `animacao\ferramentas\motion-guide\render.cmd starter`; Mac `python3 animacao/ferramentas/motion-guide/mac_guide.py starter`. Deve sair um MP4 em `animacao/ferramentas/motion-guide/renders/starter/`. Abra pra ela ver.
3. **HyperFrames** (montagem): `python _system/setup/skills_hyperframes.py` (instala as skills e copia pro cérebro) e `npx -y hyperframes --version` pra confirmar.

### 3.2 Gerar vídeo no PC (Windows + NVIDIA de 12 GB ou mais)

1. **ComfyUI Desktop:** peça pra ela baixar e instalar de `https://www.comfy.org/download`. Na instalação: escolher **NVIDIA**, e como pasta de instalação uma pasta no disco dos modelos (ex.: `D:\ComfyUI`). Ela abre o app uma vez, espera carregar e **fecha** (inclusive o ícone perto do relógio).
2. **Configurar:** `python _system/setup/configurar_comfy.py --models "<disco>/ComfyUI/models"`. Isso aponta a pasta de modelos, põe a saída em `animacao/projetos/` deste cérebro, instala o nó ComfyUI-GGUF e grava o `maquina.json` da fila. Leia a saída: se ele não achou o app, siga o que ele diz.
3. **Modelos:** mostre o tamanho e o espaço livre (`python _system/setup/baixar_modelos.py --listar`), confirme e rode **em segundo plano** (demora; 36 GB a 100 Mbit/s são ~50 min):
   `python _system/setup/baixar_modelos.py "<disco>/ComfyUI/models" basico` (mais `fala` e `fala-alternativa` se ela escolheu).
   Ele retoma se cair; se der erro, rode de novo. Enquanto baixa, siga com os outros passos.
4. **Teste** (depois dos modelos): ela abre o ComfyUI; rode com o Python do ComfyUI (`comfy_python` no `maquina.json`):
   `<comfy_python> animacao/ferramentas/producao-local/comfy_run.py animacao/ferramentas/producao-local/workflows/quadro-anime-animagine.json teste`
   Deve aparecer uma imagem em `animacao/projetos/exemplo-curta/gerados/teste/`. Mostre pra ela. Se aparecer em outro lugar, a pasta de saída não pegou: rode o passo 2 de novo com o app fechado.

### 3.3 Voz em japonês (opcional)

1. `winget install --id astral-sh.uv -e` (ou `pip install uv`).
2. Clone ao lado do ComfyUI: `git clone https://github.com/Aratako/Irodori-TTS "<disco>/ComfyUI/tts/Irodori-TTS"` e, dentro dela, `uv sync --extra cu128` (baixa ~5 GB).
3. Registre na fila: `python _system/setup/configurar_comfy.py --models "<disco>/ComfyUI/models" --tts "<disco>/ComfyUI/tts/Irodori-TTS" --so-maquina`.
4. Teste com uma frase curta em japonês e `--voice-caption` (comando no README da produção local, seção "Voz") e toque o resultado pra ela.

### 3.3b RunPod (quem não tem a placa)

Não instale ComfyUI nem modelos neste computador. Leve a pessoa pelo passo a passo da seção "SEM PLACA DE VÍDEO" do `START_HERE.txt`, um passo por vez, esperando ela fazer cada um: conta e crédito (o pagamento é dela, você não mexe em cartão), volume de 80 GB, pod com o template oficial de ComfyUI do RunPod, download dos modelos pelo terminal do pod com `baixar_modelos.py` e `modelos.json`, nó ComfyUI-GGUF pelo Manager, e um teste com `workflows/quadro-anime-animagine.json`. No fim, lembre: desligar o pod ao terminar.

A fila (`fila.py`) não roda com o ComfyUI remoto. Nesse caso, a pessoa gera plano por plano no navegador e salva em `gerados/<ep>/local/takes/<plano>-t1.mp4`; o rascunho (`fila.py ... montar`) e a montagem rodam no computador dela.

### 3.4 Fechar

1. `python _system/setup/checar.py` e mostre o resultado.
2. Atualize `maquinas` no `_system/configurado.json` com as partes instaladas.
3. Explique o estúdio em 5 linhas: onde ficam os projetos, o flow (`animacao/PRODUCAO.md`), o projeto de exemplo, e como pedir as coisas ("cria um projeto novo de curta", "monta a lista de planos", "roda a fila", "faz a câmera do plano 3 no motion guide", "monta o episódio no HyperFrames").
4. Diga o que ficou faltando (passos que falharam ou que ela deixou pra depois) e que dá pra rodar "configura a animação" de novo a qualquer hora.
5. Registre no `log.md`.
