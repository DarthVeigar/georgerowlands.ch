// Copy each notebook's public/ folder (data its live marimo cells fetch in the browser, such
// as exported model weights) to static/notebooks/<notebook>/, where those cells request it.
// Mirrors sync-assets.mjs: wipe + recopy on each build.
import { cp, mkdir, readdir, rm, stat } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';

const root = fileURLToPath(new URL('..', import.meta.url));
const notebooks = join(root, '..', 'notebooks');
const to = join(root, 'static', 'notebooks');

await rm(to, { recursive: true, force: true });
let copied = 0;
for (const entry of await readdir(notebooks, { withFileTypes: true })) {
	if (!entry.isDirectory() || entry.name.startsWith('.')) continue;
	const from = join(notebooks, entry.name, 'public');
	const isDir = await stat(from).then((s) => s.isDirectory(), () => false);
	if (!isDir) continue;
	await mkdir(join(to, entry.name), { recursive: true });
	await cp(from, join(to, entry.name), { recursive: true });
	copied++;
}
console.log(`synced ${copied} notebook public folder(s) -> static/notebooks`);
