import { cp, rm } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const from = fileURLToPath(new URL('../../vault/assets', import.meta.url));
const to = fileURLToPath(new URL('../static/assets', import.meta.url));

await rm(to, { recursive: true, force: true });
await cp(from, to, { recursive: true });
console.log('synced vault/assets -> static/assets');
