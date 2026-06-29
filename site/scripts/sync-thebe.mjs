// Vendor the thebe + thebe-lite browser bundles into static/thebe/ (served self-hosted, since
// thebe-lite cannot be loaded from a CDN). Mirrors sync-assets.mjs: wipe + recopy on each build.
// Maps / licenses / .d.ts are skipped to keep the static payload lean.
import { cp, mkdir, rm } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';

const root = fileURLToPath(new URL('..', import.meta.url));
const to = join(root, 'static', 'thebe');
const sources = [
	join(root, 'node_modules', 'thebe', 'lib'),
	join(root, 'node_modules', 'thebe-lite', 'dist', 'lib')
];

const skip = (/** @type {string} */ src) =>
	!src.endsWith('.map') &&
	!src.endsWith('.LICENSE.txt') &&
	!src.endsWith('.d.ts') &&
	!/[\\/]types[\\/]/.test(src);

await rm(to, { recursive: true, force: true });
await mkdir(to, { recursive: true });
for (const from of sources) {
	await cp(from, to, { recursive: true, filter: skip });
}
console.log('synced thebe + thebe-lite -> static/thebe');
