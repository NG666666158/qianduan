# Vue Workspace Page Map

This project now uses Vue 3 + Vite as the default frontend entry.

## Routes

- `/` - Home creation workspace with prompt composer, mode tabs, promo strip, and discovery sections.
- `/create` - Unified generation history and recent job management.
- `/video` - Video creation center for text/image-to-video, motion presets, and video jobs.
- `/image` - Image generation center for prompt creation, reference images, and style presets.
- `/avatar` - Digital human workspace for avatar scenes, voice status, public avatars, and industry avatar tabs.
- `/agent` - Agent landing/workflow page for viral video, ad video, story video, and UGC prompts.
- `/models` - Redirects to `/agent` for backward compatibility.
- `/marketing-studio` - Marketing studio with ad creation modes, category filters, template grid, and bottom composer.
- `/templates` - Redirects to `/marketing-studio` for backward compatibility.
- `/use-cases` - Scenario video template hub with business-category filters.
- `/tools` - AI tools center for commonly reused editing and generation utilities.
- `/effects` - Video/photo effects library with effect-category tabs and template cards.
- `/assets` - Asset library for videos, images, voices, project files, and brand materials.
- `/download` - App download and cross-device product page.
- `/about` - Redirects to `/download` for backward compatibility.
- `/api-docs` - API platform page for backend integration, usage, keys, and endpoint examples.

## Integration Notes

- Router definitions live in `src/router/index.ts`.
- Shared navigation data lives in `src/data/workspace.ts`.
- Backend calls should go through `src/services/studioApi.ts`.
- Set `VITE_API_BASE_URL` to point the Vue app at a real backend. It defaults to `/api`.
