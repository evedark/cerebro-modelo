# CLAUDE.md

## Primeiro uso

**Se o arquivo `_system/configurado.json` não existe, este cérebro ainda não foi instalado.** Antes de qualquer outra coisa, mesmo que a pessoa peça outra tarefa, rode a skill `configurar` (`.claude/skills/configurar/SKILL.md`), começando pelas perguntas. Isso vale também quando a pessoa escrever "instala", "configura", "setup" ou parecido.

## Depois de instalado

Leia nesta ordem antes de escrever qualquer coisa:

1. `AGENTS.md`: o manual do cérebro (mapa, início de sessão, regras, estilo, segurança).
2. `_system/wiki-schema.md`: formato das páginas, do `index.md` e do `log.md`.
3. Se for mexer em `animacao/`: `animacao/AGENTS.md`.

Este arquivo só acrescenta o que é do Claude Code:

- **Você escreve as skills** em `.claude/skills/`. Se a pessoa também usa o Codex, rode `node _system/sync-agent-skills.mjs` depois de criar ou mudar uma skill, pra ele ler a mesma versão em `.agents/skills/`. Nunca edite `.agents/skills/` à mão.
- **Uma skill aponta pro playbook, não copia a regra.** A regra mora num arquivo do cérebro (README, playbook) e a skill manda ler esse arquivo na hora de rodar. Assim ela é mudada num lugar só.
- Assine suas entradas no `log.md` com `- Agent: claude-code`.
