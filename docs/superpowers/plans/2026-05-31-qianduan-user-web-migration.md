# qianduan User-Web Migration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild the `ai-tool-market` user-facing frontend so its primary page structure, visual style, and creator experience are based on `D:\github\qianduan`, while preserving every existing `user-web` business capability.

**Architecture:** Keep `D:\github\ai-tool-market\user-web` as the application and deployment root. Migrate `qianduan` as the presentation layer and interaction model, but keep the existing `user-web` API client, authentication store, route guards, dynamic tool form contracts, task lifecycle, media result rendering, credits, billing, library, community, Agent, and PPT workflows. The frontend must continue to communicate with the Spring Boot backend through `/api/v1/*` and generated media through `/generated/*`.

**Tech Stack:** Vue 3, Vite, TypeScript, Vue Router, Pinia, Tailwind CSS 4 in `user-web`, lucide-vue-next, Spring Boot backend APIs, SSE task progress stream, Docker/Nginx deployment.

---

## 0. Migration Principles

- `qianduan` owns the target user experience: layout density, navigation style, homepage, video/image pages, composer panel, visual tone, and first-screen creation workflow.
- `user-web` owns the business contract: API types, authentication, task creation, task polling/SSE, generated media handling, user account, credits, billing, material library, community, Agent, and PPT.
- Do not replace `user-web` with a raw copy of `qianduan`. That would remove working business flows.
- Do not change backend API contracts unless a separate backend migration plan is approved.
- Do not hardcode model/tool parameters that are currently driven by backend tool configuration.
- Every migrated page must prove functional equivalence before the old page is removed.
- Each phase must be independently buildable and testable.

## 1. Current System Map

### 1.1 Existing `ai-tool-market` user-web responsibilities

Keep these modules as the source of truth unless a task explicitly replaces them with an equivalent adapter:

- `D:\github\ai-tool-market\user-web\src\api\client.ts`
  - Unified request wrapper.
  - Handles `/api/v1/*`, auth token, cookie credentials, business error format, and login redirect behavior.
- `D:\github\ai-tool-market\user-web\src\api\types.ts`
  - Frontend contract for `ApiResponse`, `ToolSummary`, `ToolDetail`, `ToolField`, `CreateTaskRequest`, `TaskDetail`, credit, Agent, and community types.
- `D:\github\ai-tool-market\user-web\src\api\toolApi.ts`
  - Loads categories, tool lists, search results, and tool detail fields.
- `D:\github\ai-tool-market\user-web\src\api\taskApi.ts`
  - Creates tasks, streams progress events, polls status, loads task details, cancels, deletes, and regenerates tasks.
- `D:\github\ai-tool-market\user-web\src\store\authStore.ts`
  - Bootstraps login state and current user.
- `D:\github\ai-tool-market\user-web\src\router\index.ts`
  - Defines public/protected routes and login redirection.
- `D:\github\ai-tool-market\user-web\src\components\DynamicForm\DynamicForm.vue`
  - Renders backend-defined tool fields.
- `D:\github\ai-tool-market\user-web\src\components\ResultRenderer\ResultRenderer.vue`
  - Renders text, JSON, image, audio, video, and report task results.
- `D:\github\ai-tool-market\user-web\src\pages\Dashboard\Page.vue`
  - Current business workspace and task creation flow.
- `D:\github\ai-tool-market\user-web\src\pages\ToolList\Page.vue`
  - Current tool marketplace.
- `D:\github\ai-tool-market\user-web\src\pages\ToolDetail\Page.vue`
  - Current tool detail and route to tool usage.
- `D:\github\ai-tool-market\user-web\src\pages\ToolUse\Page.vue`
  - Current dynamic tool usage page.
- `D:\github\ai-tool-market\user-web\src\pages\TaskStatus\Page.vue`
  - Current task progress page using SSE plus fallback polling.
- `D:\github\ai-tool-market\user-web\src\pages\TaskResult\Page.vue`
  - Current task result page.
- `D:\github\ai-tool-market\user-web\src\pages\MyTasks\Page.vue`
  - Current user task list.
- `D:\github\ai-tool-market\user-web\src\pages\MaterialLibrary\Page.vue`
  - Current generated asset/material library.
- `D:\github\ai-tool-market\user-web\src\pages\Billing\Page.vue`
  - Current credits and recharge flow.
- `D:\github\ai-tool-market\user-web\src\pages\AgentHome\Page.vue`
  - Current Agent user flow.
- `D:\github\ai-tool-market\user-web\src\pages\PptWorkspace\Page.vue`
  - Current PPT workflow.

### 1.2 Target `qianduan` visual responsibilities

Use these modules as the main source for the new presentation layer:

- `D:\github\qianduan\src\components\WorkspaceShell.vue`
  - Target shell/navigation direction.
- `D:\github\qianduan\src\components\ComposerPanel.vue`
  - Target creator input and video/image/agent mode controls.
- `D:\github\qianduan\src\components\WorkspaceHeading.vue`
  - Target section heading pattern.
- `D:\github\qianduan\src\components\UiKit.vue`
  - Target repeated UI primitives.
- `D:\github\qianduan\src\views\HomeView.vue`
  - Target homepage structure.
- `D:\github\qianduan\src\views\CreateView.vue`
  - Target creation workspace structure.
- `D:\github\qianduan\src\views\VideoView.vue`
  - Target video landing/generator page.
- `D:\github\qianduan\src\views\ImageView.vue`
  - Target image landing/generator page.
- `D:\github\qianduan\src\views\ToolsView.vue`
  - Target tool center layout.
- `D:\github\qianduan\src\views\AssetsView.vue`
  - Target asset/library layout.
- `D:\github\qianduan\src\styles.css`
  - Target global visual language.
- `D:\github\qianduan\src\data\workspace.ts`
  - Useful static navigation and showcase content, but must not remain the business source of truth for tools/tasks.
- `D:\github\qianduan\src\services\studioApi.ts`
  - Useful as a shape reference only. Replace with an adapter to `user-web` APIs before production use.

### 1.3 Backend and deployment contracts to preserve

- Backend API origin remains proxied by `D:\github\ai-tool-market\user-web\vite.config.ts`.
- Local development continues to proxy:
  - `/api` to `VITE_DEV_PROXY_TARGET`, normally `http://127.0.0.1:8080`.
  - `/generated` to `VITE_DEV_PROXY_TARGET`, normally `http://127.0.0.1:8080`.
- Production deployment continues to use `D:\github\ai-tool-market\deploy\nginx\default.conf`.
- User app container remains the `user-web` service in `D:\github\ai-tool-market\deploy\docker-compose.yml`.
- Generated images/videos/audio remain served through `/generated/*`.
- Task progress remains available from `/api/v1/tasks/{taskId}/events`.

## 2. Route Migration Matrix

| Target route | Target visual source | Existing business source | Auth | Migration decision |
| --- | --- | --- | --- | --- |
| `/` | Existing website login/landing | `user-web/src/pages/Login/Page.vue` | Public | Keep as the website login entry. Logged-in users continue to the migrated qianduan app. |
| `/home` | `qianduan/src/views/HomeView.vue` | post-login main page | Protected | Make this the migrated qianduan main page after successful login. |
| `/login` | Compatibility alias for login | `user-web/src/pages/Login/Page.vue` | Public | Keep as a secondary login URL; default product entry remains `/`. |
| `/create` | `qianduan/src/views/CreateView.vue` | `PolloCreate/Page.vue`, `ToolUse/Page.vue`, `taskApi.ts` | Protected | Make it the primary creation workspace. |
| `/dashboard` | Redirect or compatibility alias | `/create` compatibility redirect | Protected | Kept only as a query-preserving redirect to `/create`; the old visual page has been removed. |
| `/video` | `qianduan/src/views/VideoView.vue` | `toolApi.ts`, `taskApi.ts` | Public view, protected submit | Show video tools from backend. Submit requires login. |
| `/image` | `qianduan/src/views/ImageView.vue` | `toolApi.ts`, `taskApi.ts` | Public view, protected submit | Show image tools from backend. Submit requires login. |
| `/agent` | `qianduan` navigation plus existing Agent page | `AgentHome/Page.vue`, `agentApi.ts` | Protected | Keep current Agent workflow first, restyle shell later. |
| `/tool` and `/tools` | `qianduan/src/views/ToolsView.vue` | `PolloTools/Page.vue`, `ToolDetail/Page.vue` | Public | Use `qianduan` layout backed by real tool list/search. |
| `/tools/:id` | Restyled detail | `ToolDetail/Page.vue` | Public | Preserve backend detail loading and `/tools/:id/use`. |
| `/tools/:id/use` | New composer/detail hybrid | `ToolUse/Page.vue`, `DynamicForm.vue` | Protected | Preserve dynamic fields and task creation. |
| `/tasks` | Restyled list | `MyTasks/Page.vue` | Protected | Preserve task filtering, cancel/delete/regenerate. |
| `/tasks/:taskId/status` | Restyled progress | `TaskStatus/Page.vue` | Protected | Preserve SSE and fallback polling. |
| `/tasks/:taskId/result` | Restyled result | `TaskResult/Page.vue`, `ResultRenderer.vue` | Protected | Preserve all result block types. |
| `/assets` and `/library` | `qianduan/src/views/AssetsView.vue` | `MaterialLibrary/Page.vue` | Protected | Keep `/library` alias; make `/assets` target navigation route. |
| `/billing` and `/pricing` | New billing entry | `Billing/Page.vue` | Protected | Keep credit/recharge logic; `/pricing` can redirect to `/billing`. |
| `/community` | Existing page first | Community pages/API | Mixed | Preserve old pages until a separate visual migration. |
| `/download` | Optional qianduan static page | none critical | Public | Keep if product needs app download page. |
| `/api-platform/explore` | Optional qianduan static page | none critical | Public/Admin decision | Hide or keep as public docs according to product decision. |
| PPT workspace routes | Existing pages | `PptWorkspace/*`, `pptApi.ts` | Protected | Do not rewrite in early phases. |

## 3. Target File Structure

Create or migrate toward this structure inside `D:\github\ai-tool-market\user-web`:

```text
src/
  app/
    routes/
      publicRoutes.ts
      protectedRoutes.ts
  adapters/
    creatorAdapter.ts
    toolPresentationAdapter.ts
  components/
    pollo/
      PolloShell.vue
      PolloComposer.vue
      PolloHeading.vue
      PolloUiKit.vue
      PolloToolCard.vue
      PolloMediaCard.vue
  pages/
    PolloHome/Page.vue
    PolloCreate/Page.vue
    PolloVideo/Page.vue
    PolloImage/Page.vue
    PolloTools/Page.vue
    PolloAssets/Page.vue
  styles/
    pollo.css
```

Responsibilities:

- `components/pollo/*` contains reusable visual components imported from or adapted from `qianduan`.
- `pages/Pollo*/Page.vue` contains route-level composition and data loading.
- `adapters/creatorAdapter.ts` maps `qianduan` composer state to existing backend task contracts.
- `adapters/toolPresentationAdapter.ts` maps backend `ToolSummary`/`ToolDetail` into display cards, mode filters, cover media, and labels.
- Existing `api/*`, `store/*`, and core business pages stay available throughout migration.

## 4. Phase 0: Baseline, Inventory, and Safety Net

**Purpose:** Freeze current behavior before changing the frontend. This phase creates confidence that later visual changes do not silently remove existing functionality.

**Files to inspect only:**

- `D:\github\ai-tool-market\user-web\src\router\index.ts`
- `D:\github\ai-tool-market\user-web\src\api\types.ts`
- `D:\github\ai-tool-market\user-web\src\api\client.ts`
- `D:\github\ai-tool-market\user-web\src\api\toolApi.ts`
- `D:\github\ai-tool-market\user-web\src\api\taskApi.ts`
- `D:\github\ai-tool-market\user-web\src\store\authStore.ts`
- `D:\github\ai-tool-market\user-web\src\components\DynamicForm\DynamicForm.vue`
- `D:\github\ai-tool-market\user-web\src\components\ResultRenderer\ResultRenderer.vue`
- `D:\github\qianduan\src\router\index.ts`
- `D:\github\qianduan\src\components\ComposerPanel.vue`
- `D:\github\qianduan\src\styles.css`

**Steps:**

- [ ] Record the current `user-web` route list and identify public/protected routes.
- [ ] Record all API modules used by current user flows.
- [ ] Record all `qianduan` routes and map each to either an existing business route or a static marketing route.
- [ ] Run `npm install` in `D:\github\ai-tool-market\user-web` if dependencies are missing.
- [ ] Run `npm run build` in `D:\github\ai-tool-market\user-web`.
- [ ] Run `npm run build` in `D:\github\qianduan`.
- [ ] Start backend and `user-web`.
- [ ] Capture screenshots of current `user-web` pages:
  - Login.
  - Marketplace.
  - Tool detail.
  - Tool use.
  - Task status.
  - Task result.
  - My tasks.
  - Material library.
  - Billing.
  - Community.
  - Agent.
- [ ] Capture screenshots of current `qianduan` pages:
  - Home.
  - Create.
  - Video.
  - Image.
  - Tool.
  - Assets.

**Phase 0 pass criteria:**

- `user-web` build succeeds.
- `qianduan` build succeeds.
- Current route inventory exists in the implementation notes or PR description.
- Current screenshots exist for visual comparison.
- At least one authenticated user can log in locally.
- At least one tool can be loaded from `/api/v1/tools`.

**Do not proceed if:**

- The backend cannot serve `/api/health`.
- Login cannot complete.
- `/api/v1/tools` cannot return usable data.
- `user-web` cannot build before migration.

## 5. Phase 1: Introduce qianduan Visual System Without Replacing Business Logic

**Purpose:** Bring the target visual language into `user-web` while keeping existing routes and business pages intact.

**Files to create:**

- `D:\github\ai-tool-market\user-web\src\components\pollo\PolloShell.vue`
- `D:\github\ai-tool-market\user-web\src\components\pollo\PolloComposer.vue`
- `D:\github\ai-tool-market\user-web\src\components\pollo\PolloHeading.vue`
- `D:\github\ai-tool-market\user-web\src\components\pollo\PolloUiKit.vue`
- `D:\github\ai-tool-market\user-web\src\styles\pollo.css`

**Files to modify:**

- `D:\github\ai-tool-market\user-web\src\styles\main.css`
- `D:\github\ai-tool-market\user-web\src\main.ts`

**Steps:**

- [ ] Copy the visual shell structure from `D:\github\qianduan\src\components\WorkspaceShell.vue` into `PolloShell.vue`.
- [ ] Replace static login/start links with `user-web`-aware links:
  - Logged out: show `/`.
  - Logged in: show `/profile`, credits, and logout entry if already supported by `AppShell`.
- [ ] Copy the composer visual structure from `D:\github\qianduan\src\components\ComposerPanel.vue` into `PolloComposer.vue`.
- [ ] Remove direct dependency on `D:\github\qianduan\src\services\studioApi.ts` from the copied composer.
- [ ] Make `PolloComposer.vue` emit a typed `submit` event instead of calling any API directly.
- [ ] Copy heading and UI primitive patterns into `PolloHeading.vue` and `PolloUiKit.vue`.
- [ ] Move `qianduan` global CSS into `src/styles/pollo.css` and prefix broad selectors where needed to avoid breaking existing pages.
- [ ] Import `src/styles/pollo.css` after the current main stylesheet.
- [ ] Verify that existing `user-web` pages still render with no unexpected global style regressions.

**Phase 1 pass criteria:**

- `npm run build` succeeds in `D:\github\ai-tool-market\user-web`.
- Existing login, marketplace, tool detail, task status, result, billing, community, Agent, and PPT routes are still reachable.
- `PolloShell` and `PolloComposer` can render in an isolated temporary route or component preview without calling backend APIs.
- Existing `DynamicForm` and `ResultRenderer` are not modified or broken.
- No route behavior changes are shipped yet.

**Do not proceed if:**

- Global CSS from `qianduan` changes current business pages unexpectedly.
- `PolloComposer` still calls the old `studioApi`.
- Existing auth redirects break.

## 6. Phase 2: Route Foundation, Root Login, and Post-login Home

**Purpose:** Keep the website login page as the public root entry, then route authenticated users into the migrated qianduan home.

**Files to create:**

- `D:\github\ai-tool-market\user-web\src\pages\PolloHome\Page.vue`
- `D:\github\ai-tool-market\user-web\src\app\routes\publicRoutes.ts`
- `D:\github\ai-tool-market\user-web\src\app\routes\protectedRoutes.ts`

**Files to modify:**

- `D:\github\ai-tool-market\user-web\src\router\index.ts`
- `D:\github\ai-tool-market\user-web\src\pages\Login\Page.vue`

**Steps:**

- [ ] Move route definitions into `publicRoutes.ts` and `protectedRoutes.ts` without changing route behavior.
- [ ] Add `PolloHome/Page.vue` based on `D:\github\qianduan\src\views\HomeView.vue`.
- [ ] Keep `/` mapped to the existing login/landing page.
- [ ] Add `/home` as the authenticated qianduan-style main page.
- [ ] Keep `/login` as a compatibility alias for the same login page.
- [ ] Preserve `resolvePostLoginRedirect`.
- [ ] Confirm protected routes redirect unauthenticated users to `/?redirect=<path>`.
- [ ] Confirm logged-in users visiting `/` or `/login` are redirected to `/home` or the intended post-login route.
- [ ] Keep `/marketplace` available as the current tool list during this phase.
- [ ] Keep `/dashboard` available as the current workspace during this phase.

**Phase 2 pass criteria:**

- Public `/` renders the existing website login/landing page.
- `/home` renders the migrated qianduan homepage after login.
- `/` and `/login` can log in with existing backend auth.
- Unauthenticated access to `/home`, `/create`, `/dashboard`, `/tasks`, `/library`, `/billing`, `/agent`, and PPT routes redirects to `/`.
- Authenticated access to the same routes works after login.
- Browser back/forward navigation does not lose auth state.
- `npm run build` succeeds.

**Do not proceed if:**

- Login is unreachable from `/`.
- Existing protected pages cannot be opened after login.
- `/`, `/login`, and `/home` redirect into a loop.

## 7. Phase 3: Tool Presentation Adapter and Public Video/Image/Tools Pages

**Purpose:** Replace static `qianduan` tool cards with backend-driven data while keeping the target visual style.

**Files to create:**

- `D:\github\ai-tool-market\user-web\src\adapters\toolPresentationAdapter.ts`
- `D:\github\ai-tool-market\user-web\src\components\pollo\PolloToolCard.vue`
- `D:\github\ai-tool-market\user-web\src\components\pollo\PolloMediaCard.vue`
- `D:\github\ai-tool-market\user-web\src\pages\PolloVideo\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\PolloImage\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\PolloTools\Page.vue`

**Files to modify:**

- `D:\github\ai-tool-market\user-web\src\router\index.ts`
- `D:\github\ai-tool-market\user-web\src\utils\toolCoverMedia.ts` if existing cover helpers need extension.

**Adapter rules:**

- A video page card is video-related when `ToolSummary.outputModality` or `ToolSummary.inputModality` contains a video-like value.
- An image page card is image-related when `ToolSummary.outputModality` or `ToolSummary.inputModality` contains an image-like value.
- If modality values are inconsistent, prefer backend category and `toolType` as fallback display hints.
- `coverUrl` must be resolved exactly as existing pages do, preserving `/generated/*`.
- Card click must navigate to `/tools/:toolCode` or `/tools/:toolCode/use` according to the same rule as existing `toolEntryRoute`.

**Steps:**

- [ ] Implement `toolPresentationAdapter.ts` to map `ToolSummary` to a display model used by `PolloToolCard`.
- [ ] Implement loading state, empty state, and error state in each new public page.
- [ ] Connect `/video` to backend tools filtered for video-capable tools.
- [ ] Connect `/image` to backend tools filtered for image-capable tools.
- [ ] Connect `/tool` and `/tools` to backend tool marketplace search/list.
- [ ] Keep old `/marketplace` route as a compatibility alias until the new tool page passes acceptance.
- [ ] Ensure no static `qianduan/src/data/workspace.ts` tool list is used as the source of production tools.

**Phase 3 pass criteria:**

- `/video` renders the `qianduan` visual style and shows backend tools.
- `/image` renders the `qianduan` visual style and shows backend tools.
- `/tool` and `/tools` render backend tools with search/filter behavior at least equivalent to current marketplace.
- Tool cards navigate to existing tool detail or usage routes.
- Generated cover media loads through `/generated/*` or absolute backend-safe URLs.
- Empty category and API error states are visible and do not crash the page.
- `npm run build` succeeds.

**Do not proceed if:**

- Tool cards still come only from `qianduan` static arrays.
- Clicking a tool loses the `toolCode`.
- Backend `/api/v1/tools` errors are swallowed without user-visible feedback.

## 8. Phase 4: Creator Adapter and `/create` Workspace

**Purpose:** Make the `qianduan` composer the primary task creation experience while preserving backend dynamic tool contracts.

**Files to create:**

- `D:\github\ai-tool-market\user-web\src\adapters\creatorAdapter.ts`
- `D:\github\ai-tool-market\user-web\src\pages\PolloCreate\Page.vue`

**Files to modify:**

- `D:\github\ai-tool-market\user-web\src\components\pollo\PolloComposer.vue`
- `D:\github\ai-tool-market\user-web\src\router\index.ts`
- `D:\github\ai-tool-market\user-web\src\utils\randomUUID.ts` only if a reusable client request id helper is needed.

**Creator adapter input:**

```ts
export type CreatorMode = "video" | "image" | "agent"

export interface PolloComposerState {
  mode: CreatorMode
  prompt: string
  generationType?: string
  modelLabel?: string
  ratio?: string
  durationSeconds?: number
  quality?: string
  outputCount?: number
  uploadedAssetUrl?: string | null
}
```

**Creator adapter output:**

```ts
export interface ResolvedCreatorTask {
  toolCode: string
  params: Record<string, unknown>
  missingRequiredFields: string[]
}
```

**Mapping rules:**

- The composer must not directly choose a backend `toolCode` from a hardcoded Pollo model name.
- Resolve available backend tools using `fetchTools` and `fetchToolByCode`.
- For a generic video prompt, choose the default online video tool according to product-configured priority. If there is no priority field, use the first online video tool and show a selector.
- For a generic image prompt, choose the default online image tool according to product-configured priority. If there is no priority field, use the first online image tool and show a selector.
- Map `prompt` to the backend field whose key or name represents prompt/input text.
- Map `ratio`, `durationSeconds`, `quality`, and `outputCount` only if the selected `ToolDetail.fields` contains compatible fields.
- Required backend fields not represented in the composer must appear in an expandable advanced settings area powered by `DynamicForm`.
- Task creation must call `createTask({ toolCode, params, clientRequestId })`.
- On success, route to `/tasks/:taskId/status`.
- On `UNAUTHORIZED`, preserve redirect to `/?redirect=/create`.
- On `CREDIT_NOT_ENOUGH`, route or prompt toward `/billing`.

**Steps:**

- [ ] Implement `creatorAdapter.ts` with pure mapping functions first.
- [ ] Add unit tests for mapping prompt, ratio, duration, quality, output count, missing required fields, and unknown field behavior.
- [ ] Implement `PolloCreate/Page.vue` using `PolloShell`, `PolloComposer`, backend tool loading, and `creatorAdapter`.
- [ ] Add an advanced settings section that reuses `DynamicForm` for fields not represented by the composer.
- [ ] Submit tasks through `taskApi.createTask`.
- [ ] Route successful submissions to `TaskStatus`.
- [ ] Preserve `/dashboard` as compatibility alias until `/create` passes acceptance.

**Phase 4 pass criteria:**

- Authenticated users can create at least one video task from `/create`.
- Authenticated users can create at least one image task from `/create`.
- If the selected tool has extra required fields, the page blocks submission and shows those fields.
- Task creation payload uses real `toolCode` and `params` accepted by backend.
- Successful task creation navigates to `/tasks/:taskId/status`.
- Insufficient credits and unauthenticated states behave like the current app.
- `npm run build` succeeds.
- Mapping tests pass.

**Do not proceed if:**

- `/create` submits to old `/api/tasks`.
- The composer bypasses backend `ToolField` required fields.
- Task creation works only for one hardcoded tool.
- A failed create request leaves the UI in permanent loading state.

## 9. Phase 5: Task Status, Result, Tasks, and Asset Library Restyle

**Purpose:** Restyle post-creation workflows while preserving the task lifecycle.

**Files to create or modify:**

- `D:\github\ai-tool-market\user-web\src\pages\TaskStatus\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\TaskResult\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\MyTasks\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\MaterialLibrary\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\PolloAssets\Page.vue`
- `D:\github\ai-tool-market\user-web\src\components\ResultRenderer\ResultRenderer.vue`
- `D:\github\ai-tool-market\user-web\src\components\AssetPreviewModal.vue`

**Steps:**

- [ ] Apply `qianduan` visual layout to task status without removing `streamTaskStatus`.
- [ ] Keep polling fallback from the current status page.
- [ ] Apply `qianduan` visual layout to result page while continuing to use `ResultRenderer`.
- [ ] Verify all result block types still render:
  - Text.
  - JSON.
  - Image.
  - Audio.
  - Video.
  - Report.
- [ ] Restyle task list cards, preserving cancel/delete/regenerate.
- [ ] Map `/assets` to a restyled material library page.
- [ ] Keep `/library` as alias for compatibility.
- [ ] Preserve asset preview, download, and replay behavior.

**Phase 5 pass criteria:**

- Task status page receives SSE updates when backend supports events.
- Task status page falls back to polling if SSE fails.
- Task result page renders every supported result type.
- Generated image/video/audio URLs load from `/generated/*`.
- My tasks supports existing filters/actions.
- Asset library supports existing preview/download/replay actions.
- `npm run build` succeeds.

**Do not proceed if:**

- SSE is removed without replacement.
- Result media loads only for absolute external URLs but fails for `/generated/*`.
- Delete/cancel/regenerate actions disappear.

## 10. Phase 6: Account, Credits, Billing, Community, Agent, and PPT

**Purpose:** Finish functional parity across the rest of the original user frontend.

**Files to preserve and restyle carefully:**

- `D:\github\ai-tool-market\user-web\src\pages\Billing\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\Profile\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\CommunityDiscover\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\CommunityPost\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\InspirationCollections\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\PublicProfile\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\AgentHome\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\AgentHome\AgentChatPane.vue`
- `D:\github\ai-tool-market\user-web\src\pages\PptWorkspace\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\PptWorkspace\Editor.vue`

**Steps:**

- [ ] Restyle `Billing` to match `qianduan` shell while preserving package loading, order creation, and payment state.
- [ ] Restyle `Profile` while preserving avatar upload and community settings.
- [ ] Restyle community discovery and post detail while preserving like, favorite, same-style, publish, and collection behavior.
- [ ] Restyle Agent shell last. Do not rewrite the Agent chat/event logic during visual migration.
- [ ] Restyle PPT workspace last. Do not rewrite PPT engine calls during visual migration.
- [ ] Review all sidebar/topbar navigation entries and ensure no original feature disappears.

**Phase 6 pass criteria:**

- Credit balance loads in the new shell.
- Recharge packages load and orders can be created.
- Profile update and avatar upload work.
- Community browsing, post detail, like/favorite, and inspiration collection work.
- Agent session creation, message send, run events, and file behavior match pre-migration behavior.
- PPT workspace opens existing projects and can progress through its workflow.
- `npm run build` succeeds.

**Do not proceed to cleanup if:**

- Any original route becomes unreachable.
- Any protected route can be opened without login.
- Agent or PPT behavior regresses.

## 11. Phase 7: Compatibility Cleanup and Cutover

**Purpose:** Remove temporary aliases and old visual surfaces only after feature parity is proven.

**Files to review:**

- `D:\github\ai-tool-market\user-web\src\router\index.ts`
- `D:\github\ai-tool-market\user-web\src\components\AppShell.vue`
- `D:\github\ai-tool-market\user-web\src\pages\Dashboard\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\ToolList\Page.vue`
- `D:\github\ai-tool-market\user-web\src\pages\ToolUse\Page.vue`
- `D:\github\ai-tool-market\user-web\src\styles\main.css`
- `D:\github\ai-tool-market\user-web\src\styles\pollo.css`

**Steps:**

- [ ] Keep compatibility redirects for externally shared URLs:
  - `/dashboard` to `/create`.
  - `/marketplace` to `/tool`.
  - `/library` to `/assets`.
  - `/pricing` to `/billing`.
- [ ] Remove unused static `qianduan` showcase data from production paths after backend-driven pages are stable.
- [ ] Remove old visual-only pages only when no route references them.
- [ ] Keep reusable business components such as `DynamicForm` and `ResultRenderer`.
- [ ] Verify Docker and Nginx do not require changes.
- [ ] Update README or deployment docs with the new route map.

**Phase 7 pass criteria:**

- All target routes use the new `qianduan`-based visual system.
- Original user-side features are still present.
- Compatibility redirects work.
- No dead route imports remain.
- No primary production workflow depends on mock/static `qianduan` tool/task data. Static qianduan-style rails and showcase blocks may remain as visual/editorial content, but backend tools remain the source of truth for tool/task creation.
- `npm run build` succeeds.
- Docker deployment works with the existing `user-web` service.

## 12. Testing Strategy

### 12.1 Automated checks

Run these after every phase:

```powershell
cd D:\github\ai-tool-market\user-web
npm run build
```

If unit tests are added:

```powershell
cd D:\github\ai-tool-market\user-web
npm run test
```

If the project does not yet have a test script, add one only in the phase that introduces testable adapter logic.

### 12.2 Backend smoke checks

Run these with backend started:

- `GET /api/health` returns healthy response.
- `POST /api/v1/auth/login` succeeds for a known test user.
- `GET /api/v1/users/me` returns the logged-in user.
- `GET /api/v1/tools` returns a paginated tool list.
- `GET /api/v1/tools/{toolCode}` returns fields for at least one tool.
- `POST /api/v1/tasks` creates a task for at least one image or video tool.
- `GET /api/v1/tasks/{taskId}/status` returns task status.
- `GET /api/v1/tasks/{taskId}/events` streams or fails gracefully into polling.
- `GET /api/v1/tasks/{taskId}` returns result detail after completion.

### 12.3 Browser regression checklist

Test at desktop width and mobile width after every visual phase:

- Public homepage renders without login.
- Login page works.
- Protected pages redirect to login while logged out.
- Post-login redirect returns to the requested page.
- Sidebar/topbar active states are correct.
- Video page loads real tools.
- Image page loads real tools.
- Tool center search/filter works.
- Tool detail loads field configuration.
- Create page can submit a task.
- Advanced required fields are visible before submit.
- Task status updates progress.
- Task result displays generated media.
- My tasks list loads.
- Asset library preview opens.
- Billing page loads credit balance and recharge packages.
- Community pages load.
- Agent page loads and can send a message.
- PPT workspace opens.
- No text overlaps in the composer controls.
- No media cards collapse to zero height.
- No horizontal overflow on mobile.

### 12.4 Visual acceptance checklist

The new user frontend must match the `qianduan` direction in these ways:

- Main navigation follows the `WorkspaceShell` structure.
- First-screen home experience follows `HomeView`.
- Primary creation experience follows `ComposerPanel`.
- Video and image pages use the `qianduan` page composition and chip/dropdown style.
- Tool cards use richer visual media presentation instead of the old utilitarian card style.
- Assets page follows the `qianduan` gallery direction.
- Existing business-only pages may keep denser layouts, but they must sit inside the new shell.

### 12.5 Functional parity checklist

The migration is incomplete if any of these original capabilities are missing:

- Register/login/logout or session bootstrap.
- Current user profile.
- Tool category/list/search/detail.
- Dynamic backend field rendering.
- File/image upload for tool fields.
- Task creation.
- Task status SSE and polling fallback.
- Task result rendering for all existing block types.
- Task history.
- Task cancel/delete/regenerate.
- Generated asset preview/download/replay.
- Credit balance and billing.
- Community browse/detail/like/favorite/collection.
- Public profile.
- Agent chat and run events.
- PPT workspace.

## 13. Phase Advancement Rules

Use this decision process after each phase:

1. Build passes.
2. Browser smoke checks for that phase pass.
3. No existing completed phase regresses.
4. Authenticated and unauthenticated behavior are both checked.
5. Backend-driven data is used where required.
6. Generated media paths are checked if the phase touches images, videos, audio, or assets.
7. The phase pass criteria are all true.

Only move to the next phase when all seven conditions are satisfied.

If any condition fails:

- Stop the migration at the current phase.
- Reproduce the failure with exact route, account state, and console/network error.
- Fix the failure inside the current phase.
- Re-run the full checks for the current phase and all previously completed phases.

## 14. Key Risks and Mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Raw `qianduan` replacement removes business flows | High | Keep `user-web` as root and migrate presentation layer only. |
| Old `studioApi` points to wrong endpoints | High | Replace with `creatorAdapter` + `taskApi.createTask`. |
| Required backend fields disappear behind simplified composer | High | Always load `ToolDetail.fields`; render unmapped required fields via `DynamicForm`. |
| Auth redirect breaks if root login is replaced | High | Keep `/` as the login entry; put the qianduan main page at `/home`; preserve `resolvePostLoginRedirect`. |
| `/generated/*` media fails after migration | High | Keep Vite and Nginx proxy behavior unchanged; test generated media every phase touching media. |
| Static tool cards drift from backend tools | Medium | Use backend tools for production pages; static data only as fallback demo content. |
| Global CSS breaks old business pages | Medium | Scope `qianduan` styles under `pollo` classes where possible. |
| Agent/PPT logic is too complex for early rewrite | Medium | Keep their business pages intact until final restyle phase. |
| Mobile composer controls overlap | Medium | Test mobile view after each visual phase. |
| Large existing files make regressions hard to isolate | Medium | Add adapter files and new `Pollo*` components rather than editing large pages first. |

## 15. Recommended Commit Plan

- Commit 1: Baseline route/API inventory and no-op structure split.
- Commit 2: Add `PolloShell`, `PolloComposer`, `pollo.css` without route changes.
- Commit 3: Add `/home` as the migrated qianduan home while keeping `/` as the login entry.
- Commit 4: Add tool presentation adapter and backend-driven `/video`, `/image`, `/tool`.
- Commit 5: Add creator adapter and `/create` task submission.
- Commit 6: Restyle task status/result/tasks/assets.
- Commit 7: Restyle billing/profile/community.
- Commit 8: Restyle Agent/PPT shell.
- Commit 9: Cleanup aliases, dead imports, docs.

Each commit should build and preserve all previously accepted behavior.

## 16. Final Cutover Definition

The migration is complete when:

- The default user journey starts with the `qianduan`-style homepage.
- The main creator workflow is the `qianduan`-style composer.
- Video, image, tool, and asset pages use the `qianduan` visual system.
- All original `user-web` features listed in the functional parity checklist still work.
- No production workflow depends on `qianduan` mock/static task APIs.
- `npm run build` passes.
- Local browser verification passes for desktop and mobile.
- Deployed Docker/Nginx environment serves the new frontend without backend or media proxy regressions.

## 17. 2026-05-31 Migration Execution Ledger

This ledger records the current migration state after the first implementation pass in the isolated worktree:

```text
C:\Users\醋酸钠\.config\superpowers\worktrees\ai-tool-market\codex-qianduan-user-web-migration
```

### 17.1 Implemented in this pass

- Added `PolloShell`, `PolloComposer`, `PolloHeading`, `PolloUiKit`, `PolloToolCard`, and `PolloMediaCard` under `user-web/src/components/pollo`.
- Added `user-web/src/styles/pollo.css` and imported it from `user-web/src/main.ts`.
- Added qianduan visual assets under `user-web/asset/pollo-assets`.
- Added backend-to-presentation adapters:
  - `user-web/src/adapters/toolPresentationAdapter.ts`
  - `user-web/src/adapters/creatorAdapter.ts`
- Added qianduan-style pages:
  - `user-web/src/pages/PolloHome/Page.vue`
  - `user-web/src/pages/PolloCreate/Page.vue`
  - `user-web/src/pages/PolloTools/Page.vue`
  - `user-web/src/pages/PolloVideo/Page.vue`
  - `user-web/src/pages/PolloImage/Page.vue`
- Restyled the outer structure of `user-web/src/pages/MaterialLibrary/Page.vue` toward the qianduan assets page while preserving the existing asset card, preview, delete, publish/unpublish, and replay logic.
- Reworked user routes so `/` keeps the existing website login/landing page, `/home` hosts the migrated qianduan-style home after login, `/login` remains a compatibility login URL, `/create` hosts the new creator workspace, and compatibility redirects remain for `/dashboard`, `/marketplace`, `/library`, `/pricing`, and `/chat/:toolId`.
- Restored the old `AppShell` shell-level conveniences inside the migrated `PolloShell`: desktop sidebar collapse persistence, top search, notification entry, theme toggle, member/profile badge area, customer service entry, logout, and the credit progress panel.
- Restored `/chat/:toolId` as an accessible legacy Chat route so original chat sessions, file upload, and task-window behavior remain available; migrated tool cards now enter `/create?tool=<toolCode>`.
- Kept existing business pages for tasks, assets, billing, profile, community, Agent, and PPT, now rendered through the new `PolloShell` compatibility wrapper.
- Preserved protected-route behavior and changed unauthorized API redirects to the root login entry at `/`.
- Connected the `PolloComposer` upload button to the existing `uploadChatFile` API and passed uploaded asset URLs into `creatorAdapter`.
- Removed the homepage tool-grid static fallback for primary business content; `/home` now shows backend tools or an explicit empty/error state instead of pretending static cards are real tools.
- Added a conservative display-layer mojibake repair helper for backend seed text that was stored as UTF-8 decoded through Windows-1252/Latin-1. This is used only for user-facing labels/descriptions and does not change API payloads or task parameters.
- Fixed the local Vite proxy so temporary dev-server ports such as `http://127.0.0.1:5190` do not forward their browser `Origin` header to the backend and trigger CORS rejection during local browser login tests.
- Added bundled cover fallbacks for backend tools without `coverUrl`, plus an image-error fallback on `PolloToolCard`, so the migrated tool center does not expose broken `/placeholder.jpg` images.
- Cleared the full `vue-tsc --noEmit` typecheck by fixing existing type issues in old pages/utilities without changing their business flow.
- Ran two subagent reviews: one for migration/spec coverage and one for backend/deployment smoke planning. Their findings confirmed Phase 5/6/7 still require real backend, account, worker, media, Agent, PPT, and Nginx verification.
- Added migration guard tests and adapter tests under `user-web/src/**/*.test.mjs`, including route preservation, backend-driven primary content, composer upload mapping, and MyTasks cancel/delete/regenerate coverage.
- Added `scripts/migration_cutover_smoke.py` as an executable cutover smoke harness. Its default mode checks safe shared contracts only; real image/video provider tasks and full PPT generation/export must be explicitly enabled with production/staging tool codes, JSON params, and `--run-ppt-full`. The script rejects `local_mock_*` / `local_media_mock` tools by default so local rehearsals cannot be mistaken for production provider approval.
- Added `scripts/test_migration_cutover_smoke.py` so the cutover harness media URL extraction and JSON parameter validation are covered without adding third-party Python dependencies.

### 17.2 Current phase gate status

| Phase | Current status | Evidence | Can move forward? |
| --- | --- | --- | --- |
| Phase 0: Baseline | Passed for local frontend/backing services | `user-web` and `qianduan` builds were confirmed during the baseline pass. Route/API inventory is documented in this plan. Docker services for backend, MySQL, Redis, RabbitMQ, worker, agent-service, admin-frontend, and user-web were running during the live smoke pass. | Yes for frontend implementation. |
| Phase 1: Visual system | Passed for buildable integration and shell parity | New `pollo` components render through Vite build; no production source imports `studioApi`. `PolloShell` now preserves the old `AppShell` theme toggle, persisted desktop sidebar collapse, top search, notifications, member/profile badge area, customer service, logout, and credit progress entry. | Yes. Continue watching CSS regressions on old pages. |
| Phase 2: Route foundation/home | Passed for local authenticated browser flow | `/` and `/login` render the existing login page, `/home` is the migrated authenticated home, `/create`, `/tool`, `/video`, `/image`, protected business routes, and compatibility redirects are present. `/chat/:toolId` remains directly reachable. Browser automation logged in at `/` with `user1/123456` and landed on `/home`; the latest browser QA also verified the login modal -> password login -> `/home` flow against the Nginx-served app. | Yes for local cutover rehearsal. Re-test with production login domain before deployment. |
| Phase 3: Tool/video/image pages | Passed for frontend plus live backend list/category smoke | `/tool`, `/video`, and `/image` use `fetchTools`; `/tool` also uses categories, search, and pagination. Live `/api/v1/tools` returned online tools. PPT cards route to `/tools/banana_ppt_generator/workspace`; ordinary migrated tool cards enter `/create?tool=<toolCode>`. Tool cards now use bundled qianduan cover fallbacks when backend `coverUrl` is empty or fails to load. | Yes for frontend. |
| Phase 4: Creator workspace | Passed for adapter/build, live tool-detail smoke, local mock text task creation, and deterministic local media task creation | `/create` uses `fetchTools`, `fetchToolByCode`, `DynamicForm`, and `taskApi.createTask`. Required unmapped fields stay visible before submission. The composer upload button uses `uploadChatFile`, records uploaded asset URLs, and lets `creatorAdapter` map them into image/file fields. Live tool detail for `xiaohongshu_copywriting` returned dynamic fields. A local `mock_text_generation` model config supports controlled text-task creation. A non-production `local_media_mock` provider/tool pair now supports controlled image/video task creation without external media providers. | Yes for local migration rehearsal. Before production, repeat media creation with the production image/video providers that will actually be enabled. |
| Phase 5: Tasks/assets restyle | Passed for local text/image/video task results, queued-task cancellation API, community/media handoff, and browser-level `/assets` QA on deterministic local media | Original task status/result/history pages remain reachable inside `PolloShell`; MyTasks exposes cancel, delete, and regenerate actions through existing task APIs; asset library outer layout follows the qianduan assets direction while preserving preview/download/replay/delete/publish behavior. Browser screenshots confirm `/tasks` and `/assets` render under login. A live `xiaohongshu_copywriting` task reached `SUCCESS`, returned markdown output, regenerated successfully, and was deletable. A queued deterministic local image task was cancelled successfully and the worker skipped it after restart. Deterministic local image/video tasks reached `SUCCESS`, returned `IMAGE`/`VIDEO` result types, generated `/generated/images/...png` and `/generated/video/...mp4`, appeared in task lists, and could be published/unpublished through community APIs. Isolated Chrome/CDP browser QA on `/assets` confirmed media cards, generated image/video links, preview modal, download link, record/publish controls, replay recommendations, and direct MP4 serving. | Yes for local API/media/browser parity. Before production cutover, repeat the same checks with the chosen production image/video providers. |
| Phase 6: Account/credits/community/Agent/PPT/digital-human | Passed for account, credits, community, Agent local edges, real image/video media, and local PPT generation/export rehearsal; digital-human/comic remain blocked by provider model availability | Credit account/log/package APIs passed, and `scripts/test_recharge_flow.py` completed package and custom MOCK recharge orders. Community publish/detail/like/favorite/same-style/collection flows passed with generated task output. Real image task 29 and real video task 30 reached `SUCCESS`, persisted backend `/generated/*` artifacts, and published community posts. PPT project list and `banana_ppt_generator` workflow metadata load; full local PPT rehearsal created binding 11/project `c9dd9948-0d06-4cce-9150-136e0efc9dce`, generated outline/descriptions/images, exported PPTX/PDF, and produced partial editable PPTX after enabling local `export_allow_partial`. Digital-human tasks 31-36 proved login, task creation, SSE, worker dispatch, failure callback, and credit release paths, but Seedance is not production-ready: the bound 1.5 Pro model does not support reference-audio `r2v`, and a temporary Seedance 2.0 config returned Ark `ModelNotOpen`. | Do not mark Phase 6 complete until strict editable PPTX can run without `--ppt-editable-allow-partial`, and digital-human/comic are either bound to an activated Seedance 2.0-compatible model or moved to a verified InfiniteTalk endpoint. |
| Phase 7: Cleanup/cutover | Nginx local deployment and migrated user-web runtime smoke passed; cleanup/cutover still not ready for deleting the old source | Compatibility aliases needed for old shared URLs remain documented. User-web container proxy works, and the Nginx overlay serves the migrated app through port 80 while the Docker user-web container on 5173 is also running the migrated `user-web`. The deployment path serves `/`, `/api/health`, authenticated `/api/v1/*`, and generated PNG/MP4 files under `/generated/*`; public `/api/internal/*` remains blocked with 404. Local baseline/cutover rehearsals are strong, but final approval still lacks HTTPS non-local `--require-all-gates`, strict editable PPTX, and digital-human/comic provider success. | No. Do not delete the old 5173-era source or make 5190/ migrated user-web the only source of truth until the strict cutover smoke returns `approvalReady: true` on the target staging/production domain. |

### 17.3 Verification commands run

Run from:

```powershell
cd C:\Users\醋酸钠\.config\superpowers\worktrees\ai-tool-market\codex-qianduan-user-web-migration\user-web
```

Unit and migration guard tests:

```powershell
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --test src\**\*.test.mjs
```

Historical result from the first migration guard pass:

```text
26 tests passed, 0 failed
```

This has been superseded by the later 28-test run in section 17.6.

Production build:

```powershell
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' 'node_modules\vite\bin\vite.js' build
```

Result:

```text
build succeeded
warning: main bundle is larger than 500 kB
```

Production source guard scan:

```powershell
rg -n 'to: "\/(avatar|marketing-studio|video-effects|download|api-platform\/explore)"|studioApi|\/api\/tasks|@\/data\/workspace|qianduan\/src\/data' src --glob '!**/*.test.mjs'
```

Result:

```text
no production matches
```

Whitespace check:

```powershell
git diff --check
```

Result:

```text
no whitespace errors
```

Route HTTP smoke against the Vite dev server on `http://127.0.0.1:5190`:

```text
/                                      200
/home                                  200
/login                                 200
/tool                                  200
/video                                 200
/image                                 200
/create                                200
/chat/text_to_video                    200
/tools/text_to_video/use               200
/assets                                200
/tasks                                 200
/agents                                200
/community                             200
/community/inspirations                200
/profile                               200
/billing                               200
/tools/banana_ppt_generator/workspace  200
```

Unauthenticated browser route verification:

```text
Chrome headless screenshot of http://127.0.0.1:5190/home rendered the existing login modal, confirming protected /home returns unauthenticated users to the login entry before the migrated app.
```

Authenticated browser route verification:

```text
Root login form at http://127.0.0.1:5190/ submitted user1/123456 and landed on http://127.0.0.1:5190/home.
The migrated home showed User One, credit balance, and the qianduan-style H1 "思维不停，创作不止".
Screenshots were written under docs/superpowers/artifacts/.
```

Authenticated page screenshots captured:

```text
auth-home-1440.png
auth-create-1440.png
auth-tools-1440.png
auth-video-1440.png
auth-image-1440.png
auth-tasks-1440.png
auth-assets-1440.png
auth-billing-1440.png
auth-agent-1440.png
auth-ppt-1440.png
auth-create-fixed-1440.png
auth-tools-fixed-1440.png
auth-ppt-fixed-1440.png
root-login-to-home-fixed-1440.png
```

Mobile viewport browser QA at `390 x 844`:

```text
Public/marketing-facing migrated pages:
- /tool   -> AI 工具中心, no horizontal overflow, no mojibake, no broken tool-card images
- /video  -> 瞬间将愿景变成视频, no horizontal overflow, no mojibake
- /image  -> 创作你的下一张杰作, no horizontal overflow, no mojibake

Authenticated protected pages after mobile password login with user1/123456:
- /home                                  -> 思维不停，创作不止, no horizontal overflow, no mojibake
- /create                                -> 想象一下，剩下的交给 AI, no horizontal overflow, no mojibake
- /tasks                                 -> 我的任务, no horizontal overflow, no mojibake
- /assets                                -> 资产, no horizontal overflow, no mojibake
- /billing                               -> 会员与算力, no horizontal overflow, no mojibake
- /agent                                 -> Agent, no horizontal overflow, no mojibake
- /tools/banana_ppt_generator/workspace  -> AI PPT 生成器, no horizontal overflow, no mojibake
```

Mobile screenshots written under `docs/superpowers/artifacts/`:

```text
mobile-home-auth-fixed-390.png
mobile-create-auth-fixed-390.png
mobile-tasks-auth-fixed-390.png
mobile-assets-auth-fixed-390.png
mobile-billing-auth-fixed-390.png
mobile-agent-auth-fixed-390.png
mobile-ppt-auth-fixed-390.png
mobile-tools-fixed-390.png
```

Type check:

```powershell
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' node_modules\vue-tsc\bin\vue-tsc.js --noEmit
```

Result:

```text
passes with 0 errors
```

Backend and Docker service smoke:

```powershell
Invoke-WebRequest http://127.0.0.1:8080/api/health
docker compose ps
Invoke-WebRequest http://127.0.0.1:5190/api/v1/tools?page=0&size=5
Invoke-WebRequest http://127.0.0.1:5173/api/health
Invoke-WebRequest http://127.0.0.1:5173/home
```

Result:

```text
backend health: SUCCESS, mysql ok, redis ok
compose services running: backend, mysql, redis, rabbitmq, worker, agent-service, user-web, admin-frontend
local Vite proxy /api: 200
container user-web /api proxy: 200
container user-web /home: 200
```

Live authenticated API smoke:

```text
POST /api/v1/auth/login user1/123456                         SUCCESS
GET  /api/v1/users/me                                        SUCCESS
GET  /api/v1/tasks?pageNo=1&pageSize=5                       SUCCESS
GET  /api/v1/credits/account                                 SUCCESS, available balance observed
GET  /api/v1/credits/logs?pageNo=1&pageSize=5                SUCCESS
GET  /api/v1/credits/recharge-packages                       SUCCESS
GET  /api/v1/community/posts?pageNo=1&pageSize=5             SUCCESS
PATCH /api/v1/users/me/community-settings                    SUCCESS
GET  /api/v1/agent/sessions?pageNo=1&pageSize=5              SUCCESS
GET  /api/v1/agent/workspaces?pageNo=1&pageSize=5            SUCCESS
GET  /api/v1/agent/model-configs                             SUCCESS
GET  /api/v1/ppt/projects                                    SUCCESS
GET  /api/v1/tools/banana_ppt_generator                      SUCCESS, PPT_WORKSPACE integration present
GET  /api/v1/tools/xiaohongshu_copywriting                   SUCCESS, dynamic fields present
```

Recharge flow smoke:

```powershell
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\test_recharge_flow.py
```

Result:

```text
package MOCK recharge order credited
custom MOCK recharge order credited
All recharge API steps passed
```

Worker fake image-generation smoke:

```powershell
docker exec ai-supermarket-worker python /app/scripts/run_fake_image_generation_test.py
```

Result:

```text
FAKE_IMAGE_GENERATION_TEST_PASSED
success payload contained /generated/images/99120/image-1.png and image-2.png
```

Historical Nginx deployment smoke attempt:

```powershell
docker compose -f deploy\docker-compose.yml -f deploy\docker-compose.nginx.yml up -d nginx
docker pull nginx:1.27-alpine
```

Result:

```text
blocked by local Docker image pull/network resolution:
- docker.1ms.run/node:22-alpine DNS resolution failed during compose dependency resolution
- registry-1.docker.io nginx:1.27-alpine pull timed out
```

This was superseded by the later registry-override Nginx smoke in section 17.6.

### 17.4 Known verification gaps

- Browser QA used both the in-app Browser automation path and a local Chrome DevTools automation fallback. Desktop screenshots and mobile viewport screenshots were captured.
- The login entry contract is now explicit: `/` is the website login page, and successful login redirects into the migrated qianduan main page at `/home`. This was verified locally with `user1/123456`.
- Controlled text-task creation, completion, regeneration, deletion, queued cancellation, material listing, and community publish/interactions are verified. Controlled image/video creation is now verified with seeded deterministic local media tools. Production cutover still needs the same checks against the real media providers that will be enabled for users.
- `/generated/*` media proxy behavior is proven for fresh deterministic local PNG and MP4 artifacts through backend, Vite proxy, and Nginx. Production cutover should repeat the same check with real provider artifacts.
- MyTasks delete and regenerate are proven on a completed text task; cancel is proven on a queued local media task through the same backend API. The cancellation copy gap has been addressed in source: backend cancellation now writes the neutral user-facing `任务已取消`, frontend task status rendering sanitizes cancelled progress/failure messages, and MyTasks separates `CANCELLED` from the failed bucket with its own `已取消` filter. Browser spot-check on fresh media tasks is still listed below for final cutover rehearsal.
- Agent ordinary runs, tool-confirmation runs, cancellation, and insufficient-credit behavior are verified locally.
- PPT project list, tool config, route entry, workspace rendering, banana-slides startup, `/health`, and BFF project create/detail/list/delete are verified. PPT outline/description/image generation and export remain blocked until real banana-slides provider credentials or database API settings are configured; the current local empty `.env` is only a health/BFF smoke enabler.
- Nginx local deployment smoke now passes with `${DOCKER_REGISTRY:-docker.1ms.run/}nginx:1.27-alpine`. Production cutover still needs an environment-specific smoke run after DNS/TLS/domain configuration is applied.
- Backend Java/Maven regression tests for local mock seed behavior now pass inside the Maven Docker image. Full backend test suite still should run in CI before merge.
- Previous `AppShell` shell-level conveniences are now locally proven in `PolloShell`: theme toggle, sidebar-collapse persistence, top search, notifications, profile/member badge, and credit progress panel. Keep these in the staging regression checklist before production cutover.
- `scripts/migration_cutover_smoke.py` now exists to turn the remaining production gates into repeatable checks. Its baseline checks include the public Nginx negative contract that `/api/internal/health` must return 404. Image/video task gates require generated media to be served from the backend `/generated/*` path, so provider-only external URLs cannot count as production cutover approval. Those image/video gates also open the authenticated `/api/v1/tasks/{taskId}/events` SSE endpoint and require a `text/event-stream` status payload before polling, so a broken event-stream proxy cannot be hidden by polling success alone. When `--run-ppt-full` is enabled, PPTX/PDF/editable-PPTX gates also fetch the returned download URLs and reject SPA/HTML fallbacks. A skipped item in that script is not a production pass; it means the required real tool code, task params, or PPT provider settings were not supplied. Local mock tools require `--allow-mock-tools`, and any run using that flag is a local rehearsal only. Final staging/production approval should use `--require-all-gates`, which fails fast unless image, video, media publish, and full PPT gates are all enabled, and also rejects local or non-HTTPS base URLs. The JSON summary distinguishes baseline from approval with `approvalMode`, `pendingProductionGates`, and `approvalReady`; final approval requires `approvalReady: true`, not just `ok: true`.

### 17.5 Next required checks before production cutover

1. Repeat image/video task creation from `/create` with the real production media providers, not only `local_media_mock`.
2. Confirm task status receives SSE updates or falls back to polling for production image/video tasks.
3. Confirm task result renders production-generated video/image media from `/generated/*`.
4. Repeat `/assets` preview, download, delete, publish/unpublish, and replay behavior in the browser on production media assets. Deterministic local media point-and-click QA and API-level media publish/unpublish are already proven.
5. Spot-check MyTasks cancel/delete/regenerate once more in the browser on media tasks; API-level cancel/delete/regenerate paths are already proven.
6. Repeat Agent ordinary/tool/cancel/low-credit checks in staging if model, rate-limit, or credit settings differ from local.
7. Configure a strict editable-PPTX path that does not require `--ppt-editable-allow-partial`; the local partial editable export is only a rehearsal.
8. Activate/configure a Seedance 2.0-compatible Ark model for reference image + reference audio, or configure a reachable InfiniteTalk endpoint, then rerun `digital_human_agent` and `ai_comic_drama_agent` as real successful tasks with backend `/generated/*` results.
9. Re-run Docker/Nginx deployment smoke in the target deployment environment after DNS/TLS/domain changes, and verify `/`, `/api/*`, `/generated/*`, and the `/api/internal/*` public 404 block.

The preferred command shape for these checks is:

```powershell
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\migration_cutover_smoke.py `
  --base-url https://<staging-or-production-domain> `
  --account <test-user> `
  --password <test-password> `
  --require-all-gates `
  --image-tool-code <real-image-tool-code> `
  --image-params-json '<json accepted by that tool>' `
  --video-tool-code <real-video-tool-code> `
  --video-params-json '<json accepted by that tool>' `
  --publish-media `
  --run-ppt-full
```

If `--image-tool-code`, `--video-tool-code`, `--publish-media`, or `--run-ppt-full` is omitted, a normal baseline run reports the corresponding gate as skipped and must not be counted as cutover approval. With `--require-all-gates`, the script exits before network checks instead of allowing those skips.
Do not add `--allow-mock-tools` to staging/production cutover commands; it exists only for local deterministic rehearsals. `--require-all-gates` is intentionally limited to HTTPS non-local staging/production domains, so localhost and plain HTTP runs remain baseline/rehearsal evidence only. Treat `ok: true` plus `approvalReady: false` as not production-ready.

### 17.6 2026-06-01 continuation evidence

Login entry:

```text
User clarification: `/` is the website login page.
Verified behavior: successful login with user1/123456 redirects to `/home`, the migrated qianduan main page.
```

Local text model seed:

```text
RED evidence:
POST /api/v1/tasks for xiaohongshu_copywriting initially failed with 400 PARAM_ERROR:
"no enabled model config supports TEXT_GENERATION"

Fix:
DataInitializer now seeds a non-production `mock_text_generation` row in `agent_model_configs`.
The live local database was backfilled with the same config so the currently running backend could process text tasks.

Regression test added:
backend/src/test/java/com/aiminilab/aitoolmarket/config/DataInitializerTextModelConfigTest.java
backend/src/test/resources/data-initializer-agent-model-configs.sql

Test execution status:
Not run locally because Java/Maven are unavailable and Docker Maven image pull is blocked by registry/network.
```

Frontend verification:

```powershell
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --test src/**/*.test.mjs
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' .\node_modules\typescript\bin\tsc -p tsconfig.json --noEmit
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' .\node_modules\vite\bin\vite.js build
git diff --check
```

Result:

```text
28 user-web tests passed
TypeScript check exited 0
Vite build succeeded with only the existing chunk-size warning
git diff --check exited 0, with only Git CRLF warnings
```

Real text task smoke:

```text
createdTaskId: 2
status: SUCCESS
progress: 100
resultType: MARKDOWN
regeneratedTaskId: 3
regeneratedStatus: SUCCESS
deleteCode: SUCCESS
```

Material and community smoke:

```text
taskId: 4
taskStatus: SUCCESS
materialListed: true
postId: 4
postStatus: PUBLISHED
promptVisible: false
liked: true
favorited: true
sameStyleCount: 1
createdCollectionId: 2
collectionItemCountAfterAdd: 1
```

Agent service fixes and tests:

```text
Fix 1: AgentModelConfig.apiKey now normalizes null to an empty string for local/internal backend contexts.
Fix 2: MockChatModel.ainvoke/astream now accept and ignore extra kwargs such as `tools`.

pytest -q tests/test_model_client.py -k mock_model_stream_ignores_tools
Result: 1 passed

pytest -q tests/test_backend_client.py -k null_model_api_key
Result: 1 passed

pytest -q tests/test_backend_client.py tests/test_model_client.py
Result: 19 passed
```

Agent ordinary run:

```text
sessionId: 4
runId: 3
runStatus: SUCCESS
consumedCredits: 1
eventTypes included:
run.started, router.started, router.candidates, router.fallback,
intent.detected, memory.context_frozen, message.delta, message.completed, run.completed
```

Agent tool run:

```powershell
docker exec -i ai-supermarket-agent-service python /app/scripts/e2e_agent_smoke.py
```

Result:

```text
finalStatus: SUCCESS
eventTypes included:
tool.recommendations, tool.selected, tool.arguments_preview,
tool.confirmation_required, tool.confirmed, tool.started,
tool.task_dispatched, tool.task_progress, tool.finished,
message.completed, run.completed, memory.candidate_created
```

PPT status:

```text
Earlier status:
GET /api/v1/ppt/projects returned SUCCESS with projectCount 0.
GET /api/v1/tools/banana_ppt_generator returned SUCCESS and includes PPT_WORKSPACE integration.
http://127.0.0.1:5001/health failed because the banana-slides engine is not running.
docker compose --profile banana-slides up -d banana-slides failed because engines/banana-slides/.env is missing.

Updated status:
Created a local ignored `engines/banana-slides/.env` containing comments only, with no fake provider secrets.
docker compose --profile banana-slides -f deploy/docker-compose.yml -f deploy/docker-compose.nginx.yml build banana-slides --progress plain completed successfully.
docker compose --profile banana-slides -f deploy/docker-compose.yml -f deploy/docker-compose.nginx.yml up -d banana-slides completed successfully.
GET http://127.0.0.1:5001/health returned 200:
{ "status": "ok", "message": "Banana Slides API is running" }

PPT BFF smoke through ai-tool-market backend:
POST /api/v1/ppt/projects created bindingId 1, projectId 67709854-5c2f-48b8-8758-1815967f72f1, status DRAFT.
GET /api/v1/ppt/projects/1 returned creationType idea, title "Local PPT BFF smoke", pages 0.
GET /api/v1/ppt/projects listed the created binding.
DELETE /api/v1/ppt/projects/1 succeeded.

Generation boundary:
POST /api/v1/ppt/projects/1/generate/outline returned HTTP 400 code PPT_ENGINE_ERROR:
"GOOGLE_API_KEY (from database settings or environment) is required".
This proves the remaining PPT blocker is real provider credentials/settings, not route wiring, container startup, or BFF connectivity.
```

Agent cancellation and insufficient-credit edges:

```text
Cancellation setup:
New temporary user_id 4 created a tool run that reached WAITING_USER_CONFIRMATION.
runId: 5
estimatedCredits: 20
creditBefore: balance 100, frozen 0, available 100
creditWhileWaiting: balance 100, frozen 20, available 80

POST /api/v1/agent/runs/5/cancel:
cancelResponseStatus: CANCELLED
finalStatus: CANCELLED
creditAfterCancel: balance 100, frozen 0, available 100
eventTypes included:
run.started, intent.detected, tool.recommendations, tool.selected,
tool.arguments_preview, tool.confirmation_required, run.failed

Insufficient credit setup:
New temporary user_id 5 credit account was set to balance 0, frozen 0, available 0.
POST /api/v1/agent/sessions/{sessionId}/messages returned:
HTTP 400
code: AGENT_CREDIT_NOT_ENOUGH
message: Agent 可用算力不足
The temporary account was restored to balance 100, frozen 0 after the check.
```

Generated media status:

```text
Earlier status:
The old fake image URL `/generated/images/99120/image-1.png` returned 404 on backend and Vite proxy because the local generated-media directory was empty.

Updated status:
Fresh deterministic local image/video artifacts now prove `/generated/*` behavior through backend, Vite proxy, and Nginx.
Cutover still requires the same check with the production media providers that will be enabled for users.
```

Local deterministic media provider:

```text
Provider/model seed:
- backend model provider `local_media_mock` supports IMAGE_GENERATION and VIDEO_GENERATION outside production mode.
- DataInitializer seeds non-production tools:
  - local_mock_image_generator
  - local_mock_video_generator

Worker behavior:
- image handler persists a deterministic PNG via GeneratedImagePersister.
- video handler writes a short deterministic MP4 via imageio-ffmpeg.

Regression tests:
docker run --rm -v "${PWD}\worker:/app" -w /app deploy-worker python -m unittest discover -s tests -v

Result:
Ran 11 tests in 0.548s
OK
```

Backend local seed regression:

```powershell
docker run --rm -v "${PWD}:/workspace" -v maven-test-repo:/root/.m2/repository -v "${PWD}\deploy\config\maven-settings-china.xml:/root/.m2/settings.xml:ro" -w /workspace/backend docker.1ms.run/maven:3.9-eclipse-temurin-17 mvn -B -Dtest=DataInitializerTextModelConfigTest test
```

Result:

```text
Tests run: 4, Failures: 0, Errors: 0, Skipped: 0
BUILD SUCCESS
```

Backend image build:

```powershell
docker compose -f deploy/docker-compose.yml build backend
```

Result:

```text
Image deploy-backend built successfully with -DskipTests package during Docker build.
```

Local media task smoke through backend/Vite:

```text
local_mock_image_generator:
taskId: 7
status: SUCCESS
resultType: IMAGE
imageUrl: /generated/images/7/image-1.png
backend media: 200 image/png, 68 bytes, PNG signature
Vite proxy media: 200 image/png, 68 bytes, PNG signature

local_mock_video_generator:
taskId: 8
status: SUCCESS
resultType: VIDEO
videoUrl: /generated/video/8/video-1.mp4
backend media: 200 video/mp4, 4681 bytes, ftyp signature
Vite proxy media: 200 video/mp4, 4681 bytes, ftyp signature

Both tasks appeared in the authenticated task list.
```

Local media community publish/unpublish smoke:

```text
Image post:
postId: 7
status before delete: PUBLISHED
modality: IMAGE
coverUrl: /generated/images/7/image-1.png
public after delete: false

Video post:
postId: 8
status before delete: PUBLISHED
modality: VIDEO
coverUrl: /generated/video/8/video-1.mp4
public after delete: false
```

Nginx local deployment smoke:

```powershell
docker compose -f deploy/docker-compose.yml -f deploy/docker-compose.nginx.yml up -d nginx
docker compose -f deploy/docker-compose.yml -f deploy/docker-compose.nginx.yml up -d --force-recreate --no-deps backend worker agent-service
```

Result:

```text
Nginx image now uses ${DOCKER_REGISTRY:-docker.1ms.run/}nginx:1.27-alpine.
ai-supermarket-nginx is running on port 80.

GET http://127.0.0.1/                                  200 text/html
GET http://127.0.0.1/api/health                        200 application/json
GET http://127.0.0.1/generated/images/7/image-1.png    200 image/png, 68 bytes
GET http://127.0.0.1/generated/video/8/video-1.mp4     200 video/mp4, 4681 bytes
GET http://127.0.0.1/api/internal/health               404

Direct service health after recreate:
GET http://127.0.0.1:8080/api/health                   200
GET http://127.0.0.1:8090/health                       200
```

Authenticated Nginx API smoke:

```text
POST /api/v1/auth/login with account/password           SUCCESS
GET  /api/v1/users/me                                  SUCCESS
GET  /api/v1/tasks?pageNo=1&pageSize=5                 SUCCESS
GET  /api/v1/community/posts?pageNo=1&pageSize=3       SUCCESS
GET  /api/v1/tools/local_mock_image_generator          SUCCESS
GET  /api/v1/tools/local_mock_video_generator          SUCCESS
```

Authenticated Nginx image/video task smoke:

```text
local_mock_image_generator:
taskId: 9
status: SUCCESS
progress: 100
resultType: IMAGE
media: /generated/images/9/image-1.png
Nginx media response: 200 image/png, 68 bytes
signature: 89 50 4e 47 0d 0a 1a 0a 00 00 00 0d

local_mock_video_generator:
taskId: 10
status: SUCCESS
progress: 100
resultType: VIDEO
media: /generated/video/10/video-1.mp4
Nginx media response: 200 video/mp4, 4681 bytes
signature: 00 00 00 20 66 74 79 70 69 73 6f 6d

Both tasks appeared in the authenticated task list returned through Nginx.
```

Queued task cancellation smoke:

```text
Setup:
Stopped ai-supermarket-worker temporarily so a new local_mock_image_generator task would remain QUEUED.

Created task:
taskId: 11
status: QUEUED

POST /api/v1/tasks/11/cancel:
status: CANCELLED
progress: 100
progressMessage: 管理员已取消任务

Follow-up:
GET /api/v1/tasks/11/status returned CANCELLED.
GET /api/v1/tasks/11 returned detailStatus CANCELLED and result null.
Worker was restarted and logged: skip terminal task taskId=11 status=CANCELLED.

Follow-up source fix:
The old smoke above captured the pre-fix backend progress message. `TaskMapper.cancel` now persists `任务已取消`, `TaskCreditApiTest#userCanFilterCancelAndRegenerateOwnTasks` asserts that API contract, and `user-web/src/utils/taskStatusLabels.ts` sanitizes cancelled progress/failure display so historical `管理员已取消任务` messages are not surfaced in the migrated UI.
```

Browser-level `/assets` QA:

```text
Earlier limitation:
The in-app Browser runtime returned: "No Codex browser route is available for browser session ..."
Local listening debug ports 9210 and 9410 returned protected session responses, not ordinary CDP.

Updated browser QA used an isolated local Chrome/Edge instance through CDP.

Authenticated `/assets` page state:
url: http://127.0.0.1/assets
cardCount: 8
imageCards: 3
videoCards: 2
generatedLinks included:
- http://127.0.0.1/generated/video/10/video-1.mp4
- http://127.0.0.1/generated/images/9/image-1.png
- http://127.0.0.1/generated/video/8/video-1.mp4
- http://127.0.0.1/generated/images/7/image-1.png
- http://127.0.0.1/generated/images/6/image-1.png
page text included Studio.ai, 1,195 credits, User One, 资产, Local Mock Video, and Local Mock Image.

Preview modal state:
hasAnyPreview: true
hasImagePreview: true
hasVideoPreview: true
hasDownloadLink: true
hasRecordButton: true
hasPublishButton: true
hasReplayRecommendations: true
modal text included the video asset prompt "nginx acceptance video", record, publish, and replay recommendation/tool entries.

Direct media probe:
GET http://127.0.0.1/generated/video/10/video-1.mp4 returned 200 video/mp4, 4681 bytes.
```

Login and shell-parity browser QA:

```text
Route entry:
Opened http://127.0.0.1/ through the Nginx-served app.
The login modal was present, switched to password login, and submitted user1/123456.

Verified:
- login redirected to http://127.0.0.1/home
- `.pollo-workspace` loaded on `/home`
- desktop top search was visible
- member/profile area was present
- credit panel was present
- desktop sidebar collapsed, stored `ai_tool_market_sidebar_open=0`, and added `pollo-workspace--sidebar-collapsed`
- desktop sidebar restored and stored `ai_tool_market_sidebar_open=1`
- theme toggle changed `data-theme` from `light` to `dark` and stored `ai_tool_market_theme=dark`
- notification popover opened
- top search routed to `/tool?keyword=local`, and the tool page search input retained `local`
- desktop viewport had no horizontal overflow at 1440px
- mobile viewport 390x844 kept the menu visible, hid the top search, opened the sidebar, showed the backdrop, and had no horizontal overflow
```

Fresh frontend verification after shell-parity restoration:

```text
TypeScript:
`node .\node_modules\typescript\bin\tsc -p tsconfig.json --noEmit` exited 0.

User-web tests:
28 tests passed, 0 failed.

Production build:
Vite transformed 1975 modules and built successfully in 6.95s, with only the existing chunk-size warning.

Diff hygiene:
`git diff --check` exited 0, with only Git CRLF conversion warnings.
```

Cutover smoke harness baseline:

```powershell
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m py_compile scripts\migration_cutover_smoke.py
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m py_compile scripts\migration_cutover_smoke.py scripts\test_migration_cutover_smoke.py
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m unittest scripts.test_migration_cutover_smoke
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\migration_cutover_smoke.py --base-url http://127.0.0.1 --account user1 --password 123456
```

Result:

```text
py_compile exited 0.
Cutover harness unit tests ran 17 tests and passed.
Baseline smoke exited 0.
Passed checks:
- `/`, `/home`, `/create`, `/tool`, `/video`, `/image`, and `/assets` served HTML through Nginx.
- `/api/health` returned SUCCESS with backend/mysql/redis ok.
- `/api/v1/tools` returned 8 tools.
- `/api/v1/community/posts` returned SUCCESS.
- `/api/internal/health` returned the required public Nginx 404.
- login and `/api/v1/users/me` passed for user1.
- `/api/v1/credits/account` returned available 1195 / totalGranted 1200.
- `/api/v1/ppt/projects` returned SUCCESS.

Skipped by design until real production/staging config is supplied:
- real image provider task
- real video provider task
- real PPT generation/export

Frontend regression after adding the cutover harness:
- `node --test src/**/*.test.mjs` passed 28 tests.
- `tsc -p tsconfig.json --noEmit` exited 0.
- `vite build` transformed 1975 modules and built successfully in 7.64s with only the existing chunk-size warning.
- `git diff --check` exited 0 with only Git CRLF conversion warnings.

Task cancellation copy/status follow-up:
- Backend cancellation source now persists `任务已取消` instead of the previous admin-oriented copy.
- `TaskCreditApiTest#userCanFilterCancelAndRegenerateOwnTasks` was updated to assert the neutral cancellation progress message. The current Windows workspace still cannot execute `backend/mvnw` directly, but `docker.1ms.run/maven:3.9-eclipse-temurin-17` now runs `mvn -B -Dtest=TaskCreditApiTest test` successfully through Docker.
- Frontend status helpers now sanitize cancelled task progress/failure messages, expose a distinct `cancelled` view kind, and keep `CANCELLED` out of the failed helper.
- MyTasks now exposes a separate `已取消` filter/count instead of folding cancelled tasks into `失败`.
- Fresh frontend verification after this change: `node --test src/**/*.test.mjs` passed 35 tests, `tsc -p tsconfig.json --noEmit` exited 0, and `vite build` transformed 1975 modules and built successfully in 7.27s with only the existing chunk-size warning.

Task result URL parsing follow-up:
- Added `user-web/src/utils/taskResultBlocks.test.mjs` to cover result parsing for explicit image arrays, top-level `imageUrl`, `/generated/outputs/*` image artifacts, and upload-only/reference-only JSON.
- `buildTaskResultBlocks` now prefers generated output URLs and skips input/reference/upload media when constructing image result blocks, so uploaded reference assets are not shown as generated outputs in TaskResult, Dashboard, Chat, or MaterialLibrary consumers.
- The parser now infers image modality from generated PNG/JPEG/WebP/GIF output paths beyond `/generated/images/*`, while continuing to support existing `/generated/images/*` result payloads.
- Fresh frontend verification after this change: `node --test src/**/*.test.mjs` passed 40 tests, `tsc -p tsconfig.json --noEmit` exited 0, and `vite build` transformed 1975 modules and built successfully in 7.51s with only the existing chunk-size warning.

Asset library pagination follow-up:
- `MaterialLibrary/Page.vue` no longer stops at the first successful-task page. It tracks `currentPage`, `hasNextPage`, and `loadingMore`, appends additional successful task pages through `loadMoreMaterials`, and keeps the load-more control reachable even when the current client-side filter has no visible assets yet.
- `user-web/src/migrationGuards.test.mjs` now guards against reintroducing the old hardcoded `pageNo: 1, pageSize: 80` asset-library fetch.
- Fresh frontend verification after this change: `node --test src/**/*.test.mjs` passed 41 tests, `tsc -p tsconfig.json --noEmit` exited 0, and `vite build` transformed 1975 modules and built successfully in 7.69s with only the existing chunk-size warning.
- Browser runtime note: Vite at `http://127.0.0.1:5173/assets` and backend `/api/health` were reachable, but the in-app Browser route was unavailable in this session, so a fresh browser screenshot/interaction pass for the new load-more button remains in the staging/browser checklist.

Asset publish-state restoration follow-up:
- Root cause: private task assets are reconstructed from `TaskDetail` after refresh, but `TaskDetailResponse` did not expose the published `community_posts` row, while the preview modal toggles publish/unpublish from `asset.communityPostId`.
- Backend contract now adds `communityPostId` and `communityPromptVisible` to task detail/list responses by looking up the task owner's approved `PUBLISHED` `community_posts` row. `TaskCreditApiTest#taskDetailAndListExposePublishedCommunityPostState` captures the expected detail/list JSON contract.
- Frontend `TaskDetail` and `assetFromTask` now preserve that state, and both `/assets` and `/dashboard` update the local task cache after publish/unpublish so the open preview and refreshed cards do not regress to "publish again".
- Verification run: `node --test src/utils/assetPreviewAdapter.test.mjs` first failed with `undefined !== 99`, then passed after implementation. Full `node --test src/**/*.test.mjs`, `node .\node_modules\typescript\bin\tsc -p tsconfig.json --noEmit`, `node .\node_modules\vite\bin\vite.js build`, and `git diff --check` pass locally.
- Backend verification run: Docker/Maven `mvn -B -Dtest=TaskCreditApiTest test` first exposed a test fixture issue (`ai_tasks.output_modality` does not exist in `schema-test.sql`) and order-dependent frozen-credit leakage between tests. The test now resets task/result/outbox/community/credit fixture state before each method and sets image modality on `ai_tools`, matching the production join path. Re-run result: 4 tests, 0 failures, 0 errors.
- `scripts/migration_cutover_smoke.py` now verifies the same publish-state contract when `--publish-media` is enabled: after publishing, it re-fetches task detail and the task list and requires both to expose the published `communityPostId`. `scripts/test_migration_cutover_smoke.py` covers success and missing-list-state failure cases.
- Runtime smoke after rebuilding/restarting the backend container from this worktree: local mock image task 17 published post 16 and emitted `task publish state restored`; cleanup verification confirmed task 17 and post 16 were no longer visible. This remains a local rehearsal because it used `--allow-mock-tools`; production cutover still requires the same smoke without mock tools against the real media providers.

Asset browser QA follow-up:
- The in-app Browser route is still unavailable in this desktop session (`No Codex browser route is available...`), so the fresh browser pass used a temporary local Chrome controlled through DevTools Protocol.
- `/assets` loaded under an authenticated local session at `http://127.0.0.1/assets`, showing asset filters, tool filters, and generated image/video/text cards. Backend task list evidence for the same session returned 8 successful tasks and 6 published rows with `communityPostId` values.
- Opening the first asset card displayed the preview modal with `公开主页`, `这个作品已经展示在你的公开主页中。`, and `撤回公开`, proving the refreshed private asset path surfaces the persisted publish state in the browser UI. Screenshots were captured to the local temp directory during QA.
```

Cutover smoke harness mock-safety guard:

```powershell
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\migration_cutover_smoke.py `
  --base-url http://127.0.0.1 `
  --account user1 `
  --password 123456 `
  --image-tool-code local_mock_image_generator `
  --image-params-json '{"prompt":"guard should reject local mock"}'
```

Result:

```text
Exited 1 as expected.
Error: image tool 'local_mock_image_generator' is a local mock tool. Use --allow-mock-tools only for local rehearsal; do not count it as production cutover approval.
No tasks, posts, or PPT bindings were created.
```

Cutover smoke harness with deterministic local media:

```powershell
& 'C:\Users\醋酸钠\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\migration_cutover_smoke.py `
  --base-url http://127.0.0.1 `
  --account user1 `
  --password 123456 `
  --image-tool-code local_mock_image_generator `
  --image-params-json '{"prompt":"cutover smoke local image"}' `
  --video-tool-code local_mock_video_generator `
  --video-params-json '{"prompt":"cutover smoke local video"}' `
  --publish-media `
  --task-timeout 120 `
  --allow-mock-tools
```

Result:

```text
Exited 0.
Created and verified local image task 14:
- status SUCCESS
- media /generated/images/14/image-1.png
- Nginx media response image/png, 68 bytes
- task appeared in task list
- community post 13 was published and detail loaded

Created and verified local video task 15:
- status SUCCESS
- media /generated/video/15/video-1.mp4
- Nginx media response video/mp4, 4681 bytes
- task appeared in task list
- community post 14 was published and detail loaded

The script skipped only real PPT generation/export because `--run-ppt-full` was not supplied.
Cleanup verification confirmed taskIds 14/15 and postIds 13/14 no longer appear in the current user's task/community lists.
```

Phase 7 local documentation and static-data cleanup follow-up:
- Added `docs/qianduan-user-web-route-map.md` as the deployment-facing route map required by Phase 7. It records the authoritative runtime sources (`user-web/src/router/index.ts`, `user-web/vite.config.ts`, `deploy/nginx/default.conf`, and `scripts/migration_cutover_smoke.py`), the migrated route/auth matrix, compatibility redirects, proxy contract, static-data boundary, and production cutover regression checklist.
- Added `user-web/src/migrationGuards.test.mjs` coverage to keep that route map anchored to the runtime/deployment files and the remaining real-provider cutover gates.
- Removed the unused `fetchMarketplaceAITools` export that unconditionally returned `aiToolMock` data regardless of `VITE_AI_TOOL_MOCK`. This keeps production API barrels from advertising a mock-backed marketplace source while preserving explicit mock fallback paths for development/test mode.
- TDD evidence: `node --test src/migrationGuards.test.mjs` first failed because the route map lacked the required deployment source anchors and because `fetchMarketplaceAITools` was still exported; after the documentation and API cleanup, the same guard passed 14 tests.
- Compatibility redirect follow-up: `/dashboard`, `/marketplace`, `/tools`, `/library`, and `/pricing` now preserve original query parameters when forwarding to `/create`, `/tool`, `/assets`, and `/billing`. Added a migration guard for this so old shared URLs such as `/marketplace?keyword=...` keep their search context after the qianduan route cutover.
- Internal business entry cleanup: asset replay and same-style creation entry points in Material Library, Community Post, Inspiration Collections, Agent asset preview, and the legacy ToolList category cards now generate `/create` URLs directly instead of relying on `/dashboard` compatibility redirects. `/create` consumes the pending asset handoff, honors the migrated `modality` route query, pre-fills prompt/uploaded asset state, maps source asset parameters into backend fields, and carries `sourcePostId` into task creation.
- Phase 2 route foundation cleanup: route definitions are now split into `user-web/src/app/routes/publicRoutes.ts` and `user-web/src/app/routes/protectedRoutes.ts`, while `user-web/src/router/index.ts` only combines those arrays and applies the auth guard. `user-web/src/migrationGuards.test.mjs` now verifies the split route sources, compatibility redirects, and preserved route inventory together.
- Phase 7 old visual surface cleanup: after route split confirmed `/dashboard` redirects to `/create` and `/tool` uses `PolloTools/Page.vue`, removed the no-longer-routed `user-web/src/pages/Dashboard/Page.vue` and `user-web/src/pages/ToolList/Page.vue`. Deployment sync helper scripts now reference the migrated Pollo pages/components instead of those deleted visual pages, and the migration guard verifies the old files and script references stay removed.
- Cutover smoke strict-approval follow-up: `scripts/migration_cutover_smoke.py` now supports `--require-all-gates`. In that mode the script fails before network checks unless real image params, real video params, `--publish-media`, and `--run-ppt-full` are all supplied, and it refuses to combine with `--allow-mock-tools`. The route map and preferred production command now document this as the staging/production approval shape. TDD evidence: `scripts/test_migration_cutover_smoke.py` first failed on the missing CLI/validation behavior, then passed 15 tests after implementation; `user-web/src/migrationGuards.test.mjs` first failed until the route map documented `--require-all-gates`, then passed 18 tests.
- Encoding-quality follow-up: `user-web/src/migrationGuards.test.mjs` now rejects replacement characters and Unicode private-use characters from production source files, while still allowing explicit mojibake fixtures in tests. The guard first failed on a literal `U+FFFD` in `PolloShell.vue`; the component now uses an escaped `\\uFFFD` matcher instead. Fresh `node --test src/**/*.test.mjs` passed 49 tests, and a byte-level scan of non-test `user-web/src` files found no replacement/private-use characters.
- Legacy marketplace navigation follow-up: internal user actions now target the migrated `/tool` route directly instead of the `/marketplace` compatibility alias. `Chat/Page.vue` returns/offline-redirects to `/tool`, `PublicProfile/Page.vue` back navigation goes to `/tool`, and `user-web/src/migrationGuards.test.mjs` now allows `/marketplace` only in the route compatibility table and nav matching metadata.
- Nginx internal API block follow-up: `scripts/migration_cutover_smoke.py` now probes `/api/internal/health` during baseline smoke and requires a public 404 before login/task checks continue. TDD evidence: `scripts/test_migration_cutover_smoke.py` first failed because `check_public_internal_api_blocked` did not exist, then passed 17 tests after adding `Client.fetch_status` and the negative Nginx check.
- PPT export download follow-up: full PPT cutover smoke now verifies exported artifacts are actually downloadable. The harness rewrites `/files/...` engine paths and absolute engine `/files/...` URLs to the authenticated `/api/v1/ppt/files/{bindingId}/...` BFF proxy, downloads PPTX/PDF/exported editable PPTX files with the logged-in token, rejects HTML/SPA fallbacks, rejects non-BFF external download URLs as cutover approval, and requires async editable export tasks to return a download URL. The frontend PPT download resolver now applies the same absolute-engine-file rewrite before triggering browser downloads and only attaches the Bearer token to BFF file-proxy URLs. TDD evidence: `scripts/test_migration_cutover_smoke.py` first failed on the missing helpers and external URL bypass, then passed 22 tests after implementation; `user-web/src/utils/pptProjectUtils.test.mjs` first failed on the absolute engine URL bypass and missing BFF detector, then passed after the resolver fix.
- Generated media cutover follow-up: image/video task smoke now rejects provider-only external media URLs and requires the final task result to expose backend-served `/generated/*` media before fetching the artifact. If a task result contains both a provider URL and a backend `/generated/*` URL, the extractor now prefers the backend artifact so the smoke validates the deployment path instead of failing on the external URL. This aligns the real-provider cutover gate with the migration requirement that generated media proxy behavior works through the deployment host. TDD evidence: `scripts/test_migration_cutover_smoke.py` first failed because `require_backend_generated_media_url` did not exist, then passed 23 tests after wiring the guard into task verification; a follow-up red test exposed provider-URL precedence and passed after `extract_media_url` was changed to prefer `/generated/*` URLs, bringing the harness suite to 24 tests.
- Strict cutover target follow-up: `--require-all-gates` now rejects local and non-HTTPS base URLs after confirming all production gates are present, preventing localhost or plain-HTTP rehearsal runs from being counted as final staging/production approval. TDD evidence: `scripts/test_migration_cutover_smoke.py` first failed because local/non-TLS URLs were accepted, then passed 25 tests after adding the base URL guard while preserving the missing-gate error ordering.
- Smoke summary follow-up: `scripts/migration_cutover_smoke.py` now emits `approvalMode`, `approvalReady`, and `pendingProductionGates` at the top level so automated readers do not treat a successful baseline run with skipped production gates as final approval. TDD evidence: `scripts/test_migration_cutover_smoke.py` first failed because `build_summary` did not exist, then passed 27 tests after routing success and failure output through the explicit summary builder.
- Strict smoke command documentation follow-up: the executable smoke script's staging/production example now uses `--base-url https://<staging-or-production-domain>` and the `--base-url` CLI help calls out the HTTPS non-local requirement for `--require-all-gates`, so the script no longer advertises a local HTTP command as approval evidence. TDD evidence: `scripts/test_migration_cutover_smoke.py` first failed on the stale `127.0.0.1` example, then passed 28 tests after the docstring/help update.
- Pending production gates follow-up: the smoke summary now derives missing production gates from the command shape as well as explicit skipped checks, so a baseline run that omits `--publish-media` reports `media publish verification` in `pendingProductionGates` even if image/video/PPT checks were otherwise not reached. TDD evidence: `scripts/test_migration_cutover_smoke.py` first failed because `pendingProductionGates` was empty for an argument-only baseline summary, then passed 29 tests after deriving and de-duplicating the image, video, media-publish, and PPT gate names.
- Migration handoff encoding follow-up: `user-web/src/migrationGuards.test.mjs` now checks the migration plan for known mojibake tokens that previously corrupted a Codex runtime path in a copied command. TDD evidence: the new guard first failed on the corrupted runtime path, then passed after correcting it back to the real `C:\Users\醋酸钠\.cache\...` path.
- Task-status copy encoding audit: a PowerShell `Get-Content` read rendered task-status Chinese text as mojibake, but UTF-8 reads through Node and `rg` confirmed `user-web/src/api/taskApi.ts` and `user-web/src/pages/TaskStatus/Page.vue` contain the intended Chinese copy. `user-web/src/migrationGuards.test.mjs` now also scans those task-status sources for known task/progress/status mojibake fragments as a regression guard; no production task-status copy change was required.
- Task SSE cutover follow-up: image/video task smoke now verifies the authenticated `/api/v1/tasks/{taskId}/events` stream returns `text/event-stream` plus a JSON status payload before falling back to normal polling. The client reads only a bounded response prefix so long-running production tasks do not make the event-stream check wait for terminal completion. TDD evidence: `scripts/test_migration_cutover_smoke.py` first failed because `verify_task_event_stream` did not exist and then because it used full-response reads; after adding `Client.fetch_authenticated_prefix`, the SSE success and HTML-fallback rejection tests passed.
- Fresh frontend type/build follow-up: reran the current worktree frontend checks for the final cutover `npm run build` requirement. `vue-tsc --noEmit` first failed because `PolloCreate/Page.vue` treated `route.query[name]` array entries as always string even though Vue Router query arrays may contain `null`; `routeStringParam` now returns the first array entry only after a string type guard. Fresh `vue-tsc --noEmit` then passed, and a fresh Vite production build completed successfully with only the existing large-chunk warning.
- Full local regression follow-up: reran the broad local suites that are safe without real production providers. Frontend `node --test src/**/*.test.mjs` passed 55 tests, `vue-tsc --noEmit` passed, and Vite production build transformed 1977 modules successfully with only the existing large-chunk warning. Using a temporary external Python dependency target, agent-service `pytest -q tests/test_backend_client.py tests/test_model_client.py` passed 19 tests, and worker `python -m unittest discover -s tests -p 'test_local_media_mock_handlers.py' -v` passed 3 tests. Backend Docker/Maven `DataInitializerTextModelConfigTest` and `TaskCreditApiTest` each passed 4 tests with `BUILD SUCCESS`; `TaskCreditApiTest` still logs expected Redis/RabbitMQ unavailable warnings in the isolated test container, but the migration-related API assertions pass.
- Local browser route/layout follow-up: the in-app Browser route was unavailable in this desktop session (`No Codex browser route is available for browser session ...`), so the pass used a temporary local Chrome DevTools Protocol session against the Nginx-served app at `http://127.0.0.1`. The smoke logged in through `/api/v1/auth/login` with `user1/123456`, injected the same `ai_tool_market_token` storage contract the frontend uses, and verified `/`, `/home`, `/create?tool=xiaohongshu_copywriting&modality=image`, `/marketplace?keyword=poster&category=image`, and `/library?tab=published`. `/marketplace` landed on `/tool?keyword=poster&category=image`, `/library` landed on `/assets?tab=published`, all checked pages rendered non-blank, and 390 x 844 mobile checks for `/home` and `/create` reported no horizontal overflow. Screenshots were captured in the local temp directory as `qianduan-public-root-desktop.png`, `qianduan-home-desktop.png`, `qianduan-create-desktop.png`, `qianduan-home-mobile.png`, and `qianduan-create-mobile.png`. This remains local browser rehearsal evidence only; production approval still requires the HTTPS `--require-all-gates` smoke with real providers.

Digital-human and comic-drama real-provider follow-up:
- Runtime state before and after the rehearsal was checked against Docker and MySQL. The Nginx, user-web, admin-frontend, banana-slides, backend, worker, MySQL, agent-service, Redis, and RabbitMQ containers were running; `digital_human_agent` and `ai_comic_drama_agent` were restored to their original `OFFLINE` state after testing. Current restored state: `digital_human_agent` has `model_config_id=5`, `ai_comic_drama_agent` has `model_config_id=NULL`.
- Root cause fixed in worker code: Seedance clients now accept backend-bound `baseUrl`, `apiKey`, and `timeoutSeconds` instead of always using environment credentials. This fixed the earlier real task failure where the task-bound Seedance key was ignored and the provider returned `401 AuthenticationError`.
- Seedance payload compatibility fixed in worker code: data URL speech is now sent as `audio_url`, not unsupported `input_audio`; when avatar image and driving audio are both present, the payload marks them with `role: reference_image` and `role: reference_audio`. Normal image-to-video without audio keeps the image as the first-frame payload.
- The cutover smoke harness now extracts generated media URLs from Markdown result bodies as well as JSON/plain URL bodies. This is required for digital-human results because the success payload is Markdown containing `/generated/digital-human/<taskId>/final.mp4`.
- Real task evidence through the migrated Nginx/user-web/backend path:
  - Task 31 (`digital_human_agent`) failed with Seedance `401 AuthenticationError`; this proved the old worker used the wrong/env Seedance key.
  - Task 33 (`digital_human_agent`) failed with `content[2].type` invalid value `input_audio`; after the payload fix, this error disappeared.
  - Task 34 (`digital_human_agent`) failed with first/last-frame content mixed with reference media; after adding reference media roles, this error disappeared.
  - Task 35 (`digital_human_agent`) failed with `task_type r2v does not support model doubao-seedance-1-5-pro`; this shows the currently bound Seedance 1.5 Pro model cannot satisfy the digital-human reference-audio workflow.
  - Task 36 used a temporary copied Seedance 2.0 config (`doubao-seedance-2-0-260128`) and failed with Ark `ModelNotOpen`; this shows the account/model service is not activated for the needed Seedance 2.0 reference-media workflow.
- Credit safety evidence: tasks 31-36 all reached terminal `FAILED` and their task credit freezes were released. The observed balance changes near task 36 were from separate PPT/Agent operations, not stuck task freezes; `credit_accounts.frozen` returned to the pre-existing value of 1 after each digital-human task release.
- Cleanup performed: the temporary Seedance 2.0 model config row was disabled and soft-deleted by renaming its config code to `codex_temp_seedance_2_0__restored_44`; both digital-human tools were restored from `tmp_codex_digital_tool_backup_ai_tools`.
- Fresh verification after the fixes and cleanup:
  - `docker run --rm -v "${PWD}\worker:/app" -w /app deploy-worker python -m unittest tests.test_seedance_video_client tests.test_generated_image_persister tests.test_local_media_mock_handlers -v` passed 8 tests.
  - `python -m unittest scripts.test_migration_cutover_smoke -v` passed 38 tests with the Codex bundled Python runtime.
  - `git diff --check` exited 0 with only Git CRLF conversion warnings.
- Cutover conclusion: the migrated frontend/backend task lifecycle for digital-human is proven through login, create task, SSE, worker dispatch, failure callback, and credit release. The actual digital-human/comic production success gate remains blocked by provider activation/configuration, not by the migrated 5190/5173/80 frontend shell. Production approval requires an activated Seedance 2.0-compatible model or a verified InfiniteTalk endpoint, followed by successful `digital_human_agent` and `ai_comic_drama_agent` tasks that produce backend-served `/generated/*` media.
