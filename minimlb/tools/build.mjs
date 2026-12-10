// Inline src/*.js into one offline HTML file: dist/minimlb.html (and builds/minimlb-vN.html with --version N)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const src = join(root, 'src');
let html = readFileSync(join(src, 'index.html'), 'utf8');
html = html.replace(/<script src="([^"]+)"><\/script>/g, (_, f) => {
  const js = readFileSync(join(src, f), 'utf8').replace(/<\/script/gi, '<\\/script');
  return `<script>/* ${f} */\n${js}\n</script>`;
});
const vi = process.argv.indexOf('--version'), ver = vi > 0 ? process.argv[vi + 1] : null;
if (ver) html = html.replace('<title>MiniMLB</title>', `<title>MiniMLB v${ver}</title>`);
mkdirSync(join(root, 'dist'), { recursive: true });
writeFileSync(join(root, 'dist', 'minimlb.html'), html);
if (ver) { mkdirSync(join(root, 'builds'), { recursive: true }); writeFileSync(join(root, 'builds', `minimlb-v${ver}.html`), html); }
console.log('built', (html.length / 1024).toFixed(0) + ' KB', ver ? 'v' + ver : '');
