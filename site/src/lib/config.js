// Repository location, for "view source on GitHub" links. Update these two if the repo moves.
export const repo = 'https://github.com/DarthVeigar/georgerowlands.ch';
export const repoBranch = 'main';

/** GitHub blob URL for a repo-root-relative path, e.g. blobUrl('notebooks/x/e.ipynb'). */
export const blobUrl = (/** @type {string} */ path) => `${repo}/blob/${repoBranch}/${path}`;

// Services that open a notebook straight from the GitHub repository (it must be public), by
// the same owner/repo/blob/branch/path a GitHub URL uses.
const repoPath = (/** @type {string} */ path) =>
	`${repo.replace(/^https:\/\/github\.com\//, '')}/blob/${repoBranch}/${path}`;
/** Google Colab URL for a repo-root-relative .ipynb. */
export const colabUrl = (/** @type {string} */ path) =>
	`https://colab.research.google.com/github/${repoPath(path)}`;
/** molab (marimo's hosted notebooks) URL for a repo-root-relative marimo .py notebook. */
export const molabUrl = (/** @type {string} */ path) =>
	`https://molab.marimo.io/github/${repoPath(path)}`;
