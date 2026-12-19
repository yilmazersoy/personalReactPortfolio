// Checks file line limits from the portfolio-standards skill.
// .tsx files: max 150 lines, .ts files: max 200 lines. src/content/** is data only and exempt.
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";

const ROOT = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const SRC = join(ROOT, "src");
const LIMITS = { ".tsx": 150, ".ts": 200 };
const EXEMPT = [join("src", "content") + sep];

function walk(dir) {
    return readdirSync(dir).flatMap((name) => {
        const path = join(dir, name);
        return statSync(path).isDirectory() ? walk(path) : [path];
    });
}

const violations = [];
for (const file of walk(SRC)) {
    const rel = relative(ROOT, file);
    if (EXEMPT.some((prefix) => rel.startsWith(prefix))) continue;
    const ext = file.endsWith(".tsx") ? ".tsx" : file.endsWith(".ts") ? ".ts" : null;
    if (!ext || file.endsWith(".d.ts")) continue;
    const lines = readFileSync(file, "utf8").split(/\r?\n/).length;
    if (lines > LIMITS[ext]) violations.push({ rel, lines, limit: LIMITS[ext] });
}

if (violations.length) {
    console.error("Line limit exceeded:");
    for (const v of violations) console.error(`  ${v.rel}: ${v.lines} lines (limit ${v.limit})`);
    process.exit(1);
}
console.log("Line limits OK.");
