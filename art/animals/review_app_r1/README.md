# Byzantine animal animation review app R1

Local, offline review interface for the **74** existing videos in *Byzantine Animals Complete Review R2*. Open `index.html` in a browser after packaging. No server, installation, account or network needed. Keep the app folder intact; `data.js`, `media/` and `sheets/` are required.

## Reviewing

- Select wolf, deer, stag, fawn, bear or boar; pick an animation in the library.
- Play, slow playback, restart, loop or step in 1/30-second increments. Older GIF-derived videos have variable source timing, so a step is a review increment, not a guarantee of one original source frame.
- Space toggles playback, arrows step and Shift + arrows change clips when focus is outside form controls. Native video controls also provide seeking and fullscreen.
- Choose **Approve** or **Needs changes**, then write corrections. **Clear verdict** preserves notes. Filter reviewed or remaining clips; use **Next unreviewed** within the current animal.
- Notes save immediately to this browser's local storage, keyed to the video path **and SHA-256**. Moving the app, changing browsers, private mode or clearing site data can lose this local copy. **Export notes** to retain or share a JSON file with the next chat. Import merges matching hashes only; changed or unknown videos are skipped. Conflicting existing reviews require confirmation before replacement.

Earlier source approvals remain separate from new author review verdicts. Browser verdicts are offline visual feedback, **not** an official approval ledger update, native sprite export, installation or game acceptance. L-28, L-28-ANIM and C-LAND-03 retain their production/live gates. The boar attack is still a composite prototype.

## Reproducing the app

From this directory:

```text
python package.py --source "<Downloads>/Byzantine Animals Complete Review R2" --output "<Downloads>/Byzantine Animal Review App"
node review-core.test.js
```

The output must be new; the packager refuses to overwrite an existing review. All media are copied byte-for-byte, verified against frozen video hashes. `app_receipt.json` records copied media hashes, original manifest hash, application file hashes and packager hash. `review_manifest.json` is an unchanged source receipt; its old `page_sha256` describes the original R2 gallery, not the new app page. New UI hashes live in `app_receipt.json`.

For an in-app browser that does not allow `file://` navigation, the optional server supports video byte ranges and binds only to this computer:

```text
python serve.py --directory "<packaged app folder>" --port 51183
```

Visit the printed Local URL. Stop with Ctrl+C. The server does not open a browser, change files or expose the app to other computers. Avoid plain `python -m http.server` for this review: its lack of byte-range responses caused first-frame seeks to snap back to zero during QA.

To revise the interface, change only these UI source files, run checks and package into a **new** destination. Keep the media revision/hash identity unchanged only when the video bytes remain unchanged.

## Provenance and limits

UI and exact-copy packager authored in this project by Codex, 2026-10-10. No third-party UI library, icon font, remote font, texture or generated image is used. Project code/art public licence is still undecided; this does not assign one.

All images and videos reuse the R2 source media with its existing provenance. See `../completion_r1/README.md`, `../completion_r1/REVIEW_RECEIPT.json` and repository `CREDITS.md` / `docs/assets/landscape_assets.json`. AnimalMesh boar remains **local personal preview only**; other assets have their own attribution and noncommercial restrictions. Do not publicly host or redistribute this media package without clearing all source terms. No pixel, animation, source scene or official approval is changed by this application.

Review imports render user notes as text, never HTML. The app performs no network request and has no backend. Exported JSON includes relative media references and hashes, not source machine absolute paths.
