// Repository location, for "view source on GitHub" links. Update these two if the repo moves.
export const repo = 'https://github.com/DarthVeigar/georgerowlands.ch';
export const repoBranch = 'main';

/** GitHub blob URL for a repo-root-relative path, e.g. blobUrl('notebooks/x/e.ipynb'). */
export const blobUrl = (/** @type {string} */ path) => `${repo}/blob/${repoBranch}/${path}`;
