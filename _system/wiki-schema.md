# Formato da wiki

Formato das páginas, do `index.md` e do `log.md`. **Todo agente usa este arquivo.** Os manuais apontam pra cá em vez de cada um ter uma cópia, porque duas cópias acabam se contradizendo.

## O que a wiki é

Um segundo cérebro que cresce. O agente escreve e mantém as páginas; a pessoa lê, traz fontes e faz perguntas. O agente cuida da organização.

As páginas ficam em `wiki/`. Nunca apague uma página: marque `status: deprecated` ou mova pra `arquivo/`.

## Formato da página

```yaml
---
title: "Título da página"
tipo: conceito | topico | fonte | playbook | saida
tags: [tag1, tag2]
criado: AAAA-MM-DD
atualizado: AAAA-MM-DD
status: ativo | rascunho | deprecated
---
```

- Seções com `## Seção`, nunca `# H1` (o título está no topo).
- Ligue páginas entre si com `[[caminho/da-pagina]]`.
- O que veio de uma fonte diz de onde veio.
- Uma ideia, um conceito ou uma fonte por página.
- Listas e parágrafos curtos em vez de texto corrido.
- Uma página de onde outras páginas ou skills tiram regras termina com uma tabela `## Downstream`: quem usa e o que tira dela. Quem muda a regra confere essa lista.

## Operações

- **Guardar uma fonte** (artigo, vídeo, curso): leia inteira, converse sobre o que importa, escreva a página em `wiki/conhecimento/`, atualize as páginas que ela toca, o `index.md` e o `log.md`.
- **Responder uma pergunta:** procure no `index.md` e nas páginas, responda citando as páginas. Se a resposta for boa e reutilizável, ofereça salvar.
- **Revisão** (de vez em quando): páginas sem link, contradições, coisas desatualizadas, links quebrados.

## Formato do log.md

Entradas novas sempre no fim:

```
## [AAAA-MM-DD] update | Título curto
- Agent: claude-code
- O que mudou e por quê, em poucas linhas.
- O que ficou pendente.
```

Tipos: `ingest` (fonte nova), `query` (pergunta respondida e salva), `update` (mudança), `lint` (revisão).

## Nomes

- Arquivos em minúsculas, com hífen: `meu-playbook.md`.
- Datas no formato AAAA-MM-DD.
- Pasta de projeto com slug curto: `animacao/projetos/meu-curta/`.
