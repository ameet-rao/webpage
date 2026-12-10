// Loads the classic browser scripts into a Node context (engine is pure, no DOM).
import fs from 'fs'; import vm from 'vm'; import path from 'path'; import { fileURLToPath } from 'url';
const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'src');
export function loadMLB() {
  const ctx = { console, Math, Date }; ctx.globalThis = ctx; vm.createContext(ctx);
  for (const f of ['data.js', 'engine.js']) vm.runInContext(fs.readFileSync(path.join(dir, f), 'utf8'), ctx, { filename: f });
  return ctx.MLB;
}
