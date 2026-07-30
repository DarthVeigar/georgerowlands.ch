export const prerender = true;

// Concept notes live under /notes/…, so the build also emits a `notes/` directory.
// Without a trailing slash this page would be written as `notes.html` alongside it,
// and a static host asked for `/notes` may serve the directory instead — a listing,
// or a 404 where listings are off. `always` writes `notes/index.html`, so the
// directory resolves to this index page.
export const trailingSlash = 'always';
