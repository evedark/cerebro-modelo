// Copia .claude/skills/ (a árvore viva) para .agents/skills/ (a que o Codex lê).
// Uso, da raiz do cérebro:  node _system/sync-agent-skills.mjs
//
// Só copia e sobrescreve; nunca apaga. Skills ou arquivos que existem em .agents/
// e não em .claude/ são listados como órfãos no fim, para apagar à mão.
// Credenciais (.env*) e caches não são copiados: não duplicar segredo em disco.
import { cpSync, existsSync, readdirSync, statSync } from "node:fs";
import { join, relative } from "node:path";

const SRC = ".claude/skills";
const DST = ".agents/skills";
const SKIP = [/^\.env/, /^__pycache__$/, /^node_modules$/, /^\.venv$/, /\.py[cod]$/];
const skip = (name) => SKIP.some((re) => re.test(name));

if (!existsSync(SRC)) {
  console.error(`Rode da raiz do cérebro: ${SRC} não encontrado.`);
  process.exit(1);
}

const skills = readdirSync(SRC).filter((n) => statSync(join(SRC, n)).isDirectory());
for (const name of skills) {
  cpSync(join(SRC, name), join(DST, name), {
    recursive: true,
    force: true,
    filter: (p) => !skip(p.split(/[\\/]/).pop()),
  });
}
console.log(`Sincronizadas ${skills.length} skills: ${SRC} -> ${DST}`);

const orphans = [];
const walk = (dir) => {
  for (const n of readdirSync(dir)) {
    if (skip(n)) continue;
    const p = join(dir, n);
    const twin = join(SRC, relative(DST, p));
    if (!existsSync(twin)) orphans.push(p);
    else if (statSync(p).isDirectory()) walk(p);
  }
};
if (existsSync(DST)) walk(DST);
if (orphans.length) {
  console.log(`Órfãos em ${DST} (não existem em ${SRC}; apagar à mão se não servem):`);
  for (const o of orphans) console.log(`  ${o}`);
}
