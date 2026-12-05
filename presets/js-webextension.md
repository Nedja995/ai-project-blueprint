# Preset — JavaScript Browser Extension (Chrome / Edge / Safari MV3 + Firefox MV2)

> Derived from `vi-safety-extension` (Dec 2026), where these rules were tested in practice.
> **Use:** during setup, copy each block below into the named place, replace `<…>`, drop what the project does not use. Delete the `presets/` folder afterwards.

---

## → `AGENTS.md` §1 Project Identity & Stack

- **Stack:** Node.js ≥ 20 (22 LTS), JavaScript ES2022+ ESM, webpack (one build per target), Jest (`--experimental-vm-modules`), ESLint (flat config), Prettier, `web-ext` for Firefox.
- **Shell:** `<Windows cmd.exe | bash>` — single-line commands.
- **Verification commands:**
  - Test: `npm test`
  - Coverage: `npm run test:coverage`
  - Lint: `npm run lint`
  - Build: `npm run build:all` (one target: `npm run build:chrome`)
  - Firefox run: `npm run fx:run` (`web-ext run`)

---

## → `AGENTS.md` §2 Module Boundaries

```text
<project-root>/
├── scripts/                 # build.js (validates target, runs webpack per target), icon/package scripts
├── src/
│   ├── shared/              # Pure logic: constants, rule/list helpers, storage wrapper. ZERO window/document.
│   ├── background/          # service-worker.js (MV3) + background.firefox.js (MV2)
│   ├── content/             # content scripts injected at document_start (isolated world)
│   ├── popup/               # action popup (html/css/js)
│   ├── options/             # options page (html/css/js)
│   ├── utils/               # DOM helpers for content/popup/options only (create with the first feature that needs one)
│   ├── manifest/            # manifest.{chrome,edge,firefox,safari}.json
│   ├── rules/               # declarativeNetRequest static rules (MV3)
│   ├── assets/icons/        # icon.svg + generated PNGs
│   └── _locales/<lang>/     # messages.json — single i18n source
├── tests/unit/              # Jest ESM tests for src/shared/
└── docs/
```

- `src/shared/`: decisions (list updates, match rules, "show overlay?") are pure functions here so they are unit-testable; no DOM, no `chrome.tabs`.
- `src/background/`: message router + network blocking; calls `shared/`.
- `src/content/`: DOM only; never calls `tabs`, `scripting` or `declarativeNetRequest` — messages the background. Prefix every injected id/class.
- `src/utils/`: never imported by `background/` or `shared/`.

---

## → `AGENTS.md` §2b Platform Constraints

- **MV3 (Chrome, Edge, Safari):** the service worker is ephemeral (~30 s idle). No state in globals — re-read storage on every event; register all listeners synchronously at top level. Network blocking via `declarativeNetRequest` (static rules + `updateDynamicRules`). No remotely hosted **code**; remote **data** (rule lists) is allowed.
- **Firefox (MV2):** persistent background page; `webRequest.onBeforeRequest` with `["blocking"]`. The `browser.*` API is promise-based — never pass Chrome-style callbacks. Cancelling a reload keeps the old page on screen; redirect to an extension page to show a block.
- **Content scripts at `document_start`:** `document.body` may not exist yet — attach injected UI to `document.documentElement`.
- **Store policies:** no obfuscation (minification only); Firefox AMO requires source upload for minified/transpiled code.
- **Permissions:** request only what a feature uses; each permission is justified in an ADR.

---

## → `AGENTS.md` §3 Quality Gates (stack-specific lines)

- Known bug: `test.failing('B-xx: <desc>', () => { … })` (Jest ≥ 28) with the correct expectation; switch to `test(...)` in the fixing commit.
- ESM mocking: static `import`s are hoisted — load a module that reads `chrome`/`browser` at load time with `await import(...)` after the mock is set up; import `jest` from `@jest/globals`.
- Code that needs a real DOM or browser (overlay attach, tab events) gets a **manual check** in `TODO.md` — Jest runs in Node.
- Every manifest-required folder (`_locales`, `rules`, `assets`) is copied **without** `noErrorOnMissing`.

---

## → `AGENTS.md` §5 Pitfalls (starter lines)

- Load modules that read browser globals with `await import()` after mocking — static ESM imports hoist above the test body (2026-12-04).
- Never mark a documented feature "verified" without locating its code — a documented API call can exist only in the docs (2026-12-04).
- Required build folders must fail the build when missing — `noErrorOnMissing` produced a dist that did not load (2026-12-04).
- No speculative helpers — a scaffolded utils file with unused functions failed the coverage gate (2026-12-04).

---

## → `docs/architecture.md` starter ADRs

Replace AD-01 … AD-04 of the template with these; set every Status to `Not implemented` until the code exists.

**AD-01: Single Repo, Webpack Build per Target** — flat `src/` + `scripts/`; `npm run build:<target>` → `scripts/build.js` → `webpack --env target=<target>`; webpack bundles entry scripts and copies manifest, HTML/CSS, `src/rules`, `src/assets`, `src/_locales` (+ `webextension-polyfill` for Firefox). All inputs under `src/`; missing required folders fail the build.

**AD-02: Execution Context Separation** — `shared/` pure (no DOM); `utils/` DOM helpers for UI contexts only; `background/` per manifest generation; `content/` talks to background only via `runtime.sendMessage`.

**AD-03: Stateless MV3 Service Worker** — no critical state in globals; hydrate from storage on every event; top-level synchronous listener registration.

**AD-04: Storage & Cross-Browser API** — user settings in `storage.sync` via `shared/storage.js`; a failed write is visible to the user; a failed read returns defaults; large datasets in `storage.local` / IndexedDB. `<polyfill strategy>`.

**AD-05: Blocking Mechanism per Browser** — `<MV3: declarativeNetRequest static + dynamic rules; Firefox: webRequest blocking; UI: overlay / block page>`.

**AD-06: Fail-Open Safety & Zero Telemetry** — any extension error lets the page load; message handlers answer `{ ok: false, error }`; no browsing data leaves the device.

**AD-07: Test-First Quality Gate (Jest ESM)** — `src/shared/` covered by `tests/unit/` (threshold `<80 % lines / 70 % branches>`); known bugs as `test.failing` with ID + register entry.

**AD-08: Node.js Toolchain Baseline** — `engines` `>=20`; CI on current LTS versions (`<22.x, 24.x>`).

---

## → `README.md` Prerequisites

| Tool | Version | Notes |
| :--- | :--- | :--- |
| Node.js | `>= 20` | 22 LTS recommended |
| npm | `>= 9` | bundled with Node |
| Firefox | current | for `web-ext run` |
| Xcode | current | Safari only (`xcrun safari-web-extension-converter`) |
