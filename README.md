# Margin V4 · Developer Edition

A static, offline-first study notebook built for iPad and Apple Pencil, using the original V3 catalog and page IDs. The 12,556 topics and 25,112 Notes/POC pages are unchanged. Each POC now has a Development tab with a cloud IDE launcher, stable project folder, Java scratchpad, stdin and saved output log.

**Two separate repositories:** this folder is the public GitHub Pages app. The separate `Margin_V4_Private_Workspace.zip` is for a PRIVATE GitHub repository. Never upload your handwritten backups, code projects or credentials to the public Pages repository.

- `src/developer.js`: stable paths, templates and Codespaces resume links
- `src/app.js`: navigation and POC development UI
- `src/store.js` / `src/drive.js`: existing local and cloud persistence, with optional developer fields on page records
- `runtime/quick-runner.jar` and `tools/java/QuickRunner.java`: experimental browser Java compiler bridge (Built with CheerpJ, external runtime loaded only when requested)
- `quick-run.html`: experimental single-file Java playground; use trusted source only, not a sandbox
- `review.html`: self-contained desktop review; manually export changes; no Drive or Quick Run execution in this version
- `docs/SETUP.md`: deployment and acceptance tests
- `docs/V3_FEATURES.md`: original V3 features and coverage notes (historical, not the current setup instructions)

No npm installation or build is needed for deployment. Run `npm run check` and `npm test` for syntax and unit tests. `python tools/build_review.py` rebuilds the portable review file. Rebuild the Java bridge with `javac --release 17 -d /tmp/margin-classes tools/java/QuickRunner.java && jar cf runtime/quick-runner.jar -C /tmp/margin-classes .`.

Migration: back up V3 first. Deploy V4 at the same URL and use the same installed Home Screen app, OAuth client, and Google account. The OAuth client ID is configured in the app, so users do not need to enter it. Drive connection intent is remembered locally; access tokens remain in memory and are reacquired from Google when the app reopens. If Google requires interaction, tap Connect / reconnect Drive. Sync runs every 10 seconds while the page is open, visible, online and authorized; it cannot run after the app is closed. The IndexedDB name, Drive app markers and backup format remain `margin-v3` intentionally. V4 accepts V3 backups. Use V4 on all devices once you start saving code fields. There is no live collaboration; concurrent edits to a single page create recovery copies. GitHub repo setting is device-local, and the project path comes from stable topic IDs. Full IDE files live in your private repository only after commit/push, not in the notebook backup. Do not store credentials in scratchpads or source control.
