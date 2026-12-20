# AGENTS.md

{{NOME_CEREBRO}} é o segundo cérebro de {{NOME}}: lido por agentes de IA, e ao mesmo tempo o lugar onde o trabalho acontece.

Ele tem dois trabalhos, e eles não se misturam:
1. **Uma wiki que cresce:** conhecimento estável, com fonte, ligado entre si (`wiki/`).
2. **Um espaço de trabalho:** estado atual, decisões, pendências e entregas de cada área.

## Quem é {{NOME}}

{{RESUMO_PESSOA}}

Mais detalhes em `contexto/`. Leia antes de responder.

## Mapa

```
{{NOME_CEREBRO}}/
├── AGENTS.md  CLAUDE.md  README.md   manuais (fixos na raiz)
├── index.md  log.md                  catálogo e diário
├── contexto/      quem é {{NOME}}: sobre-mim.md, trabalho.md, preferencias.md
{{MAPA_AREAS}}
├── animacao/      estúdio de animação: projetos/<slug>/ (roteiro, storyboard, planos + gerados/ fora do git),
│                  ferramentas/ (fila do ComfyUI, motion guide, HyperFrames), apoio/, PRODUCAO.md (o flow)
├── wiki/          conhecimento: conhecimento/ (notas de vídeos e posts), playbooks/ (passo a passo)
├── gerados/       imagem, vídeo, PDF soltos; fora do git
├── arquivo/       entregue ou abandonado (nunca apagar, só mover pra cá)
└── _system/       regras e scripts dos agentes
```

Nunca crie páginas soltas na raiz. Na raiz ficam só os manuais, o `index.md` e o `log.md`. **Pasta nova só com o ok de {{NOME}}.**

## Início de sessão

Antes de responder ou editar, leia:

1. `contexto/sobre-mim.md`, `contexto/trabalho.md` e `contexto/preferencias.md`
2. `index.md`
3. as últimas entradas do `log.md` (a linha `Agent:` diz quem escreveu por último)

Depois procure na área certa: conhecimento em `wiki/`, trabalho em andamento na pasta da área, passo a passo repetido em `wiki/playbooks/`.

## Modos

**Consulta** (uma pergunta, ou "não mexe em nada"): procure no cérebro, responda usando ele como fonte e cite as páginas com links `[[wiki/...]]`. Não edite nada.

**Atualização** (pediram pra salvar, organizar, registrar ou mudar): decida a pasta dona do assunto, escreva, atualize o `index.md` se a estrutura da wiki mudou e registre no `log.md`.

## Regras de trabalho

- **Não passe trabalho braçal pra {{NOME}}.** Se você consegue rodar o comando ou editar o arquivo, faça. Peça só o que precisa de {{NOME}}: uma decisão, uma senha, um login, um gosto.
- **Um próximo passo anotado não é uma ordem.** O cérebro registra o que era verdade quando foi escrito. Quando pedirem pra trabalhar em X, diga o que leu e pergunte se ainda vale, antes de propor como fazer.
- **Pendências no fim.** Se a resposta deixa decisões em aberto, termine com um bloco `PENDENTE:`, uma linha por decisão, com sua recomendação.
- **Aprenda com o atrito.** Se algo deu errado por causa de uma skill ou de um manual, corrija o arquivo na fonte, em vez de só contornar.
- **Gasto de crédito ou dinheiro** (serviços pagos de imagem, vídeo, voz, anúncios) só depois de passar o preço e ter o ok.

## Estilo

{{ESTILO}}

## Segurança e privacidade

- Nunca escreva chave de API, token, senha, cookie ou dado bancário no cérebro. Credencial fica em `.env` (fora do git) ou no gerenciador de senhas.
- Nada de mídia no git: imagem, vídeo e áudio vão em `gerados/` ou no `gerados/` do projeto.
- Não apague páginas da wiki: marque `status: deprecated` ou mova pra `arquivo/`.
- Skills de terceiros (GitHub, marketplace, link colado) são lidas por inteiro antes de instalar, todos os arquivos. Mostre a {{NOME}} o que faz acesso à rede, lê credenciais ou escreve fora da própria pasta.
