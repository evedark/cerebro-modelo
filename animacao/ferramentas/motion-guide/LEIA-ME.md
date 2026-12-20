---
title: "Motion guide (câmera em C++)"
tipo: ferramenta
criado: 2026-12-20
---

# Motion guide

Greybox em C++: você descreve um plano (pro Claude escrever a cena), ele monta com formas simples e renderiza um **MP4 1080p sem som** em segundos. Serve pra testar câmera, lente, movimento e o tempo dos cortes **antes** de gastar com o modelo de vídeo. Depois, o MP4 vai como referência de movimento pro modelo de vídeo, e as imagens de referência dão a aparência. É a etapa 5 do [[animacao/PRODUCAO|flow de produção]], no lugar do Blender.

É o projeto [cpp-motion-guide](https://github.com/cth9191/cpp-motion-guide), de Chase AI, licença MIT. **Ele não vem dentro do cérebro:** a instalação (skill `configurar`) baixa do GitHub pra esta pasta. Só esta nota e o `render.cmd` são nossos; o resto é do autor, e o `README.md` e o `WORKFLOW.md` dele explicam o método.

## O que precisa

- **Windows:** Python e o **Visual Studio 2022 Build Tools** com "Desenvolvimento para desktop com C++" (a instalação cuida disso). Rode sempre pelo `render.cmd`, que carrega o compilador antes.
- **Mac:** Python 3 e as ferramentas de linha de comando do Xcode. Rode `python3 mac_guide.py`.

## Comandos (da raiz do cérebro, no Windows)

```powershell
animacao\ferramentas\motion-guide\render.cmd starter                    # cena de exemplo
animacao\ferramentas\motion-guide\render.cmd --new meu-curta-ep01-02    # cria uma cena nova
animacao\ferramentas\motion-guide\render.cmd meu-curta-ep01-02 --out ..\..\projetos\meu-curta\gerados\ep01\previz\02.mp4
```

- Cenas em `films/<nome>/film.cpp`, com nome `<projeto>-<ep>-<plano>`.
- O `--out` parte desta pasta (por isso o `..\..\projetos\`). As pastas que faltam são criadas, e um arquivo que já existe não é sobrescrito.
- Pode aparecer `'vswhere.exe' is not recognized`: vem do próprio Visual Studio e pode ignorar.

## Atualizar

A pasta é um clone do GitHub do autor: `git -C animacao/ferramentas/motion-guide pull`. As suas cenas em `films/` ficam (não estão no repositório do autor). Esta pasta inteira fica fora do git do cérebro (menos esta nota e o `render.cmd`), então as cenas chegam nos outros computadores pelo Drive ou OneDrive, não pelo git.
