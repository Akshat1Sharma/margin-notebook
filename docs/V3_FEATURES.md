# Margin · The Study Atelier — V3

An offline-first handwriting notebook for a large technical curriculum, designed around an iPad and Apple Pencil. This is a review-ready static web application. No server, framework runtime, database service, paid hosting, npm install, or Apple Developer account is required. Browser-native ES modules and SVG are used to keep deployment and maintenance simple.

## Quick review (desktop)

Open `review.html` in Chrome or Edge. It contains the complete catalog and editor. **The standalone review copy intentionally does not use IndexedDB or Google Drive**: save via **Save & share → Download full notebook backup** or **Export editable standalone HTML** before closing. An exported HTML contains the saved handwriting, objects, images, POC pages and application. Re-export after changes. iPad Files preview may not run the JavaScript; deploy the PWA to HTTPS for iPad use.

To test the real PWA locally, from this directory run `python -m http.server 8080` and open `http://localhost:8080/`. Local IndexedDB is origin-specific; the deployed website will have separate storage. Export a backup and import it to move notes between origins. For an iPad use the HTTPS deployment below rather than a plain HTTP address on a LAN.

## 1. Deploy to GitHub Pages

1. Extract the ZIP. Create a new **public** GitHub repository, for example `margin-notebook`. Public repository Pages is available on GitHub Free. The repository should contain only the source code and topic index. **Never commit your personal backup JSON or exported HTML containing your notes.** The blank `review.html` is part of the app and is safe to upload as supplied.
2. Upload the contents of the extracted project directory to the repository root (not the parent directory). Include `.nojekyll`. If the web upload omits dotfiles, create an empty file named `.nojekyll` at the root using the GitHub editor. `index.html`, `assets/`, `src/`, `data/`, `manifest.webmanifest`, `sw.js`, and `review.html` are the required runtime files; `docs/`, `tests/`, and `tools/` are development resources.
3. In repository **Settings → Pages → Build and deployment**, set **Source → Deploy from a branch**; choose `main` and `/ (root)`; click **Save**. When GitHub completes deployment, the URL will look like `https://YOUR-USERNAME.github.io/margin-notebook/`.
4. Open the deployed URL on a desktop and confirm the library loads. Then open that exact URL in Safari on the iPad. Tap **Share → Add to Home Screen → Open as Web App** (if offered) → **Add**. Start Margin from the icon. Safari and the Home Screen web app can use separate storage, so install before writing important notes. Once the service worker has finished its first cache, test offline by turning off network access and reopening. If an old version persists after a deployment, close and reopen; service worker caches are versioned. Do not clear site data unless you have a verified backup.

GitHub documentation: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
Apple iPad guide: https://support.apple.com/en-in/guide/ipad/ipadc602b75b/ipados

## 2. Connect your personal Google Drive

Google Drive integration is included, but it is not connected to an account yet. Follow these one-time steps on a computer after you know your GitHub Pages URL:

1. Sign into https://console.cloud.google.com/ with your Google account. Create a project named **Margin Notebook** (or reuse an appropriate project you control).
2. Under **APIs & Services → Library**, search for **Google Drive API** and enable it.
3. In **Google Auth Platform** (or OAuth consent screen in the older console layout), configure Branding (app name, support email, developer contact). Under Audience, choose **External** for a personal Gmail account; if testing, add your own Gmail address as a test user. A Workspace organization may allow Internal. Under Data Access, add the minimum required scope: `https://www.googleapis.com/auth/drive.file`. Follow Google's publishing/verification requirements if you intend to make the app available to other users. Google console labels can change.
4. Under **Clients → Create Client** (or Credentials → Create credentials → OAuth client ID), select **Web application**. Give it a name such as Margin Pages.
5. Add an **Authorized JavaScript origin** of `https://YOUR-USERNAME.github.io` (replace with your actual origin). **Do not include the `/margin-notebook/` path or a trailing slash.** For local testing optionally add `http://localhost:8080`. The token popup flow does not need a redirect URI. Save and copy the **Client ID** ending in `.apps.googleusercontent.com`. Never copy a client secret into the app or GitHub. The public OAuth client ID is not a secret.
6. Open the **deployed index.html app** (not `review.html`) on your iPad. Tap **Connect Drive**, paste the Client ID, then **Connect / reconnect Google Drive**. Confirm the upload notice, choose your own Google account and grant the requested permission. If the popup fails from the Home Screen, try Safari or allow the user-initiated popup, then reconnect from the installed app. Use the same OAuth client ID and the same account on all devices.
7. Write a small test note. Wait for `Synced` or tap **Connect Drive → Sync now**. In Drive, confirm the private **Margin Study Notebook** folder contains a `page-...json` file. On a different browser or device, open the same deployment, set the same Client ID, connect the same Google account and confirm the note appears. Do this test before relying on cloud storage for important notes.
8. Use **Save & share → Create a dated Google Drive archive** for an independent recovery snapshot. Also download a backup periodically and keep a separate copy in Files or another storage location.

Google Drive personal accounts include up to 15 GB shared across Drive, Gmail and Photos. API quotas, existing storage, and provider policies apply. The browser token is short-lived; when the app says **Reconnect Drive**, explicitly reconnect. No token is kept in the source code or backups, and the app never requests a client secret. No sync runs after you close the app. Offline writes remain local and sync when the app is open, online and authorized. The app's `drive.file` permission limits it to app-created/authorized files. OAuth and Drive behavior must be verified in your account; it was not tested against live Google credentials here.

Official references:
- https://developers.google.com/workspace/drive/api/guides/api-specific-auth
- https://developers.google.com/identity/oauth2/web/guides/use-token-model
- https://developers.google.com/workspace/drive/api/guides/manage-uploads
- https://support.google.com/accounts/answer/9312312

## 3. Use the notebook

- Expand Java / Spring & Spring Boot / Software Architecture & Patterns / AI Full Stack / System Design / Data Structures & Algorithms / AWS in the left navigation. The catalog has 12,556 canonical study entries and 25,112 independent Notes and POC pages. Entries that overlap exactly link to one canonical page. Search includes source hierarchy, and shows the first 250 matches to avoid rendering thousands of rows. Every note and POC has independent content.
- Tap a topic or its **POC** item. Notes start blank. Each entry has a **Source references** panel identifying original PDF, page, section path and ID when present. The POC is a blank writing canvas, not generated project content.
- Pen/highlighter: choose a preset or use the native colour picker for arbitrary colours. Thickness controls the pen and eraser radius. The Apple Pencil pressure value is used when available. Pencil-only mode uses a single finger to scroll the writing area; palm-like touch events near pen input are ignored. Finger + Pencil mode allows finger drawing. The Pan tool supports dragging the canvas. Browser palm rejection is not equivalent to native PencilKit. Real iPad behavior must be tested.
- Paper: select Ruled, Dotted, Grid or Blank, plus a custom background colour. These settings are saved per page. Page height increases as you approach the bottom, or tap Add space. Trim removes unused space without clipping existing content. Height is bounded at 250,000 logical units for browser safety; width scales to the viewport. Collapse the sidebar to maximize handwriting room.
- Eraser splits ink strokes near the chosen location and removes touched images/symbols as whole objects. Clear clears the current page; undo is available until switching pages. Settings → Clear every saved page requires `CLEAR ALL`, starts a backup download and asks for final confirmation. A clear is saved as a revision and therefore syncs. Only confirm when your backup is safe.
- Symbols: 29 built-in original vector architecture shapes (servers, DB, queue, load balancer, API gateway, cache, cloud, network, etc.). Tap a shape; use Select to move it and drag its blue corner handle to resize it. The shapes are inspired by common system-diagram notation, not copied from Excalidraw libraries. You can browse the community library using the link or import a rasterized external icon through Image. Direct `.excalidrawlib` import is not implemented.
- Image: copy a screenshot and use keyboard Paste; or Image → Paste image from clipboard (requires browser permission), or Image → Choose image from Photos / Files. iPadOS clipboard access varies; the picker is a fallback. Drag/drop works on desktop. Images are resized to a maximum 1800 pixels on the long side and stored as raster data; no network image dependency. Select to move or resize; erase/delete removes the object. Text adds short typed labels. Undo/redo holds 25 changes on the current page.
- Save & share: JSON is a portable full backup. Restore merges by page ID/revision; it does not overwrite an unrelated edited page without saving a conflict copy. Export standalone HTML embeds all notes and the topic library. Open that offline copy in a compatible desktop browser, edit it, then re-export it. For cloud sync on iPad use the deployed PWA. SVG is a vector export of current page; printing a very tall SVG can vary by browser and isn't the primary backup mechanism.

## 4. Long-term data and synchronization

The browser stores **only changed pages** in IndexedDB keyed by stable topic ID + `notes` or `poc`. Each finished stroke, clear, colour, object move/insert or completion status change is persisted as a new page revision. `Saved locally` confirms there are no pending transactions (if a failure occurs, the status warns you and recommends backup). Empty untouched pages consume no note storage. Request persistent browser storage from Settings, but browsers may deny it or evict data. Do not use browser storage as the only copy.

Google Drive synchronization runs every 45 seconds while the app is open and authorized, on reconnect and when returning to the app. The engine lists only its own app-marked files and downloads modified versions. A changed page is uploaded individually as JSON; device-specific rolling files avoid concurrent devices directly overwriting the same remote file. Large uploads use a resumable-session request; network failures leave data local for a later sync. Revisions contain a bounded ancestry list; if edits diverge, a deterministic winner is selected and the other version is stored as a separate recovery record, locally and in Drive. **Save & share → View recovered conflict copies** lets you restore a version. This is not realtime collaboration, and it is not a full version-control system: it retains divergent versions and manual dated archives, not every stroke forever. Avoid simultaneous editing of the same page in multiple tabs. Use dated archives and downloadable backups for long-term retention. Drive account deletion, storage limits, accidental deletion, and browser storage eviction are possible; no service can guarantee indefinite retention.

Private Drive folder example:
```
Margin Study Notebook/
  page-<stable-topic-id>-notes-<device-id>.json
  page-<stable-topic-id>-poc-<device-id>.json
  recovery-<page-id>-<revision>.json
  Backup-<timestamp>.json
```
The app presents the human-readable hierarchy via the source catalog; page IDs are deliberately stable for synchronization and merging. The original PDFs are not uploaded to Drive by the app. You can inspect a stored file's JSON, or use an archive to restore. Do not publish private note JSON or exports to GitHub.

## 5. Maintainable project structure

```
margin-notebook/
├── index.html                   # PWA entry / shell
├── review.html                  # generated self-contained offline/export template
├── manifest.webmanifest         # installation metadata
├── sw.js                        # versioned offline asset cache
├── .nojekyll                    # raw static hosting on GitHub Pages
├── assets/
│   ├── styles.css               # design system and responsive layout
│   └── icon-*.png               # install icons
├── src/
│   ├── app.js                   # routing, navigation, controls, exports
│   ├── ink.js                   # SVG drawing, stroke eraser, object editing
│   ├── symbols.js               # original architecture vector library
│   ├── store.js                 # IndexedDB, validation, revisions and conflict merge
│   └── drive.js                 # OAuth, Drive file API and page synchronization
├── data/
│   ├── catalog.json             # source-derived nested tree and stable topic IDs
│   ├── audit.json               # extraction counts
│   └── source-coverage.csv       # every extracted occurrence / PDF page / page ID
├── tools/
│   ├── extract_topics.py         # reproducible PDF-specific extraction
│   └── build_review.py           # regenerate standalone template after changes
├── tests/core.test.js            # basic data, eraser, and revision tests
├── docs/                         # coverage / verification notes
├── package.json                  # dependency-free syntax and test commands
└── README.md                     # this guide
```

`npm run check` validates JS syntax; `npm test` runs the core tests on Node 18+. No `npm install` required. To regenerate source data, install PyMuPDF (`pip install pymupdf`), keep the supplied PDFs under their exact names in a local private folder, and run `python tools/extract_topics.py /path/to/pdfs`. Then run `python tools/build_review.py`. New PDFs with unfamiliar formats require a new extraction rule; do not treat an arbitrary PDF as a reliable topic index automatically. Maintain stable IDs and preserve existing source paths; export a backup before any catalog migration. Bump the service-worker cache version after changing app files. Source PDFs are deliberately not included in the app repository.

## 6. Verification status

The 11 PDFs were parsed using format-specific text/layout or form-field extraction. Counts for stated checklists were checked against the documents. Source mapping is included for review; see `docs/COVERAGE.md`. Browser JavaScript and core tests passed. The standalone editor was exercised in Chromium in an isolated document: drawing, partial erasing, undo, symbol insertion, image file/paste event, paper colour, independent POC, search, backup export and restoring in a fresh browser, and editable HTML export/reopen. Direct HTTP/HTTPS browser navigation was blocked by the testing environment, so actual IndexedDB persistence across reloads, service worker installation, live Google OAuth and Drive API calls, and physical iPad pressure/clipboard/palm rejection were not end-to-end tested. These are acceptance tests to run on your deployed site before using it for important notes. This is a functional review build, not a production-certified app.
