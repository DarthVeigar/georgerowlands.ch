import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	plugins: [sveltekit()],
	// notes live in ../vault, outside the app root
	server: { fs: { allow: ['..'] } }
});
