# Wildlife review app R2 — foreleg correction

Offline personal review of all 74 existing animal clips. The deer and stag
standing, grazing, walk, gallop and two death routes use the R2 foreleg candidates.
The three approved resting clips per species and all other animals retain their
original media bytes. Nothing here is installed in the game.

Open `Downloads/Byzantine Animal Review App/index.html` and refresh an already
open page. Deer is selected initially; Stag has its own tab. Normal speed, slower
playback, single-frame steps, phase sheets and per-clip feedback are available.
Both fixed camera angles show every action frame. Deaths include a one-second
final corpse hold; both routes retain blood, and arrow death retains the arrow.

Notes are keyed to video path plus SHA-256. Revised clips start unreviewed.
Valid notes for old hashes remain in local storage and appear separately as
`archivedReviews` when exporting; they never approve a changed video. The
previous app is preserved in `Downloads/Byzantine Animal Review App Before
Foreleg R2`. Export notes before clearing browser storage or changing browsers.

`serve.py --directory <app folder> --port 51184` is an optional local HTTP server
with range support. A server or network is not required for ordinary file use.
`validate.py <app folder>` verifies all delivery/media hashes and the 74-clip
manifest. `node review-core.test.js` verifies SHA binding and note preservation.

Reproduction and limitations: `../deer_leg_timing_r2/README.md`. WildMesh deer
CC BY-NC 4.0 and other original animal restrictions still apply; this app creates
no public asset redistribution permission. Author motion review and native game
export/runtime/testing are separate gates.
