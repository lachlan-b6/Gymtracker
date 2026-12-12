# Fitness Hub

Mobile-first home gym workout tracker. No account, API, or build step required.

## Deploy to GitHub Pages
1. Create a repository, for example `Fitness-Hub`.
2. Upload **the files inside this folder** to the repository root.
3. Go to Settings → Pages → Deploy from branch → `main` / `(root)` → Save.
4. Open your Pages URL and on iPhone choose Share → Add to Home Screen.

## Features
- Four-day workout program using home equipment.
- Built-in searchable exercise library with 40+ home-gym movements, animated illustrative movement guides, links to video tutorial search results, equipment requirements and technique cues.\n- Filter by muscle group; tap to add or replace, or create a custom exercise.\n- Edit or remove exercises.
- Set-by-set weight and rep logging with completion tracking.
- Previous weights from saved sessions.
- Workout history and backup import/export.
- Weekly schedule with Wednesday swimming.

**Data:** Stored in this browser's localStorage. It does not automatically sync across devices. Back up from History regularly.

**Upgrade note:** Uses the same localStorage keys as the previous Fitness Hub 2.0 package, so saved sessions can remain available if you replace the files at the same URL in the same browser.

**Demonstrations:** The built-in animations are stylized movement illustrations, not anatomically precise instruction. The video button opens a YouTube search so you can choose an instructor; videos are not hosted or vetted by the app.

Artwork downloader: run python3 scripts/artwork.py on an internet-enabled computer, or manually run Download card artwork in GitHub Actions. Review ARTWORK-STATUS.txt for unmatched editions.
