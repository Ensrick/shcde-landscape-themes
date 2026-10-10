# Local animal review app — verification, 2026-10-10

Reviewer: Codex, **self-review**, not independent review. UI ready for the author's use; animal art, sprite export, installation and live acceptance are unchanged. Official animal issues remain open.

## Acceptance checks

| Requirement | Evidence |
|---|---|
| Browse every existing clip | Exact R2 manifest embedded as classic `data.js`; 74 unique video references. Species counts: wolf15, deer11, stag11, fawn11, bear16, boar10. Boar attack grouped under boar. All six tabs checked in the browser. |
| Play and inspect | Native video playback observed; half-speed property0.5; forward stepping observed0.334394→0.367727. Final range-served package first step, before any Play, paused at0.033333. Fullscreen/seek use native video controls. |
| Search/filter and navigate | Fawn `arrow` search leaves one Arrow death, position1/1, both adjacent buttons disabled. Needs-changes filter with no reviews shows the empty state; clear filters restores the list. |
| Persist feedback | Temporary notes and both Needs changes / Approved verdicts survived browser reload. Temporary tests cleared to unreviewed/empty; no real author verdict manufactured. |
| Export/import | Browser downloaded a JSON export containing74 reviews; actual file chooser import reports74 matching reviews. Core regression rejects bad schema/verdicts and skips unknown or changed hashes. |
| Preserve assets | Packager/validator verified175 exact copied media files;74 video SHA-256 hashes match the frozen source receipt;7,979,269 video bytes. No re-encoding or pixel changes. |
| Safe local scope | No remote libraries/fonts, backend, account or upload. Optional server binds127.0.0.1, does not open a browser, writes no files. Browser review drafts do not mutate repository approvals or the game. |

`review-core.test.js` passes species grouping, verdict/filter/search, note preservation, SHA binding, export/import validation and storage restore. `serve.test.py` passes actual handler bounded/suffix ranges, invalid-range416, exact response bodies and stale-cache prevention. `validate.py` passes copied hashes, source manifest identity and embedded media equality. `node --check app.js` passes. Browser error log empty in final smoke check.

## Observed failure and resolution

Initial QA used Python's stock `http.server`. First paused seeks snapped back to0; seeks after playback could work. This was **not evidence of a bad video or animation**. A preload change and two decoder-warmup candidates did not establish the fix; their packaged candidates remain separate in Downloads (QA1 / R1 / R2 / R3).

The original, simple stepping code was retested on an uncached origin using the range-capable handler: first step became0.033333 while still paused. Final package retains simple stepping and includes this server. The speculative playback warmups were removed. Server tests now verify the production handler's206 byte-range contract and disallow stale script304 responses when switching candidates.

Two real UI defects were also corrected before delivery: imported notes now refresh the selected textarea, and filtering updates clip position/navigation. Repainting the library preserves its scroll position.

## Limits

Automated browser policy prohibits `file://` navigation. Actual browser tests used loopback HTTP; direct-file opening was **not browser-tested**. The application uses classic scripts with no fetch/module dependency so direct-file use is designed to work in a normal browser. If a browser blocks local storage, the UI says so and retains manual JSON export. Persistence is browser/origin-local; always export before moving folders or switching browsers. No mobile viewport or assistive-technology session was performed; responsive CSS and accessible labels are present.

Existing videos contain their original baked views; this app does not create missing native facings. Frame stepping is a1/30-second increment, not exact original frame selection for variable-timing GIF-derived clips. New review verdicts remain local drafts until a later session reconciles the exported feedback with the project's approval process.

Reproduce checks from this directory:

```text
node review-core.test.js
node --check app.js
python serve.test.py
python validate.py "<packaged app folder>"
```

The final application receipt and interface screenshot are in *Downloads/Byzantine Animal Review App*. Frozen animal source gallery remains *Downloads/Byzantine Animals Complete Review R2*.
