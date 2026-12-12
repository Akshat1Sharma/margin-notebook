# Margin V4 — one-time setup (GitHub Pages + Google Drive + Codespaces)

## What you need
A personal GitHub account, a Google account, a browser, and both ZIP packages. No Oracle VM or running laptop is needed after setup. GitHub Pages serves only the app; a Codespace runs actual Java/Spring Boot code. The IDE opens in its own browser tab (or iPad multitasking); not an embedded iframe. The POC launcher does not need a GitHub token. Setup is manual and cannot be completed until you authorize the services.

## 0. Preserve any V3 notes
If using V3, export a full `.margin.json` backup from Save & share and verify that you can restore it into the offline review copy. Save a separate copy in Files or Drive. Keep your same Pages URL, existing OAuth project/client and Google account to retain IndexedDB and Drive access. Install V4 on all devices before editing; avoid mixing versions. If migrating to a different origin, import the backup there. Avoid clearing browser/site data. Browser/PWA storage may differ, so test in the Home Screen app itself.

## 1. Deploy the public notebook
1. Extract `Margin_V4_Web_App.zip`. Create or reuse your PUBLIC repository `margin-notebook` at https://github.com/new (public Pages on GitHub Free).
2. Upload **the contents**, not the outer folder, to the repository root. Include index.html, quick-run.html, review.html, src/, assets/, data/, runtime/, manifest.webmanifest, sw.js, and `.nojekyll`. The README, tests, docs and tools may also be included. Do not upload the private workspace ZIP into this repository. Use Git CLI if the browser uploader misses hidden files. If replacing V3, keep backups and replace the deployed source with V4.
3. Settings → Pages → Build and deployment → Deploy from a branch → main → /(root) → Save. Enable HTTPS if necessary. Open `https://OWNER.github.io/margin-notebook/` after deployment completes. If upgrading, close/reopen the installed app after the service worker update; do not clear site data without a verified backup.
4. iPad Safari → open the deployed URL → Share → Add to Home Screen → Open as Web App if offered → Add. Test a small note and reopen. Test offline after the initial app cache loads. The browser compiler and Codespaces require network; only the notebook is intended to work offline.

If using Git from a computer for an empty repository, from inside the extracted web-app folder:

```bash
git init -b main
git add .
git commit -m "Deploy Margin V4"
git remote add origin https://github.com/OWNER/margin-notebook.git
git push -u origin main
```
For an existing V3 repo, clone it, copy the V4 contents over the working tree, review changes, commit and push instead. Never force-push over your history.

## 2. Set up private Codespaces repository
1. Create a second **PRIVATE** personal repo named `margin-poc-workspace` (not the public notebook repo). Extract `Margin_V4_Private_Workspace.zip` and upload its contents to the root. It must contain `.devcontainer/devcontainer.json`, `templates/`, `tools/new_poc.py`, `infra/compose.yaml`, `.gitignore` and README.md. Git CLI is the safest way to ensure hidden files are included (same commands as above, but remote URL ends in `/margin-poc-workspace.git`).
2. Before starting: at https://github.com/settings/billing, review the personal account included usage and budgets. GitHub Free currently includes 120 core-hours and 15 GB-month storage; a two-core machine uses 2 core-hours/hour, i.e. ~60 hours/month if compute is the only limit. Stopped Codespaces still count toward storage. Do not add a payment method or set a positive Codespaces budget if you do not want paid overage; if billing is already configured, set a zero-dollar product budget with Stop usage when budget limit is reached enabled wherever supported and verify settings. Free quotas may change and account eligibility varies. Never assume a session is free if GitHub reports otherwise.
3. In GitHub personal settings → Codespaces, set idle timeout to 5 minutes (or shortest offered). Keep just one reusable Codespace. Open the private repository → Code → Codespaces → advanced options / New with options; select main and 2 cores if offered. Confirm the machine type. Create and open in browser. GitHub may spend included quota on initial setup. The devcontainer automatically provisions Java 21, Maven, Gradle, Python, Docker, Java/Spring VS Code extensions. Some extensions may not activate on web clients; use the terminal as fallback.
4. In terminal check `java -version`, `javac -version`, `mvn -version`, `gradle -v`, `docker --version`, `docker compose version`. If configuration fails, check the creation log; adjust the devcontainer image/features if GitHub changes availability. No live Codespace was provisioned during the build.
5. Return to Margin → choose topic → POC → Development. Enter `OWNER/margin-poc-workspace`. Click Open / resume IDE. This uses GitHub's documented quickstart URL; choose Resume if it offers an existing environment, not a new machine. A first-time launch may offer creation. The setting is saved on the current device; configure it separately on another device. Select template: Core Java, Spring Boot or Empty. Copy setup command and paste it into the terminal **from repository root** (`cd "$(git rev-parse --show-toplevel)"` if needed). The script prints the exact folder and `cd` command. It never overwrites existing projects. Each topic has a stable folder suffix, so repeated visits find the same project.
6. Enter the printed directory. For Core Java run `javac Main.java && java Main`. For Spring Boot run `mvn test` then `mvn spring-boot:run`. The included starter is pinned to Spring Boot 3.5.8 as an example, not the latest release; upgrade before external/production use. Test with `curl http://localhost:8080/api/hello` or use VS Code Ports → private forwarded 8080 → Open in Browser. The `/actuator/health` endpoint and `requests.http` examples are included. Use GitHub account authentication for private URLs. Use VS Code Java extensions for debugging, completions and project explorer. No backend needs to run on GitHub Pages.
7. For services, from repo root run `docker compose -f infra/compose.yaml up -d postgres redis` (or `kafka` separately). Use only what you need, check logs, and stop with `docker compose -f infra/compose.yaml down`. Sample local-only development credentials, ports bind to loopback; never expose databases publicly. Keep forwarded ports private. Docker images and Maven caches use storage; avoid too many services on the small machine. These Compose services were provided but not live tested here.
8. At the end of every session, save files and `git status`, `git add <project-folder>`, `git commit -m "Save POC"`, `git push` (or use VS Code Source Control). Check the project exists in the private GitHub repo. Then go to https://github.com/codespaces and explicitly stop the Codespace. Closing a tab does not immediately stop billing. Stopped instances may be deleted after inactivity; source code is recoverable only if pushed or backed up. Export database dumps separately, not passwords or live credentials. Review usage at least monthly.

## 3. Connect Google Drive
1. Open https://console.cloud.google.com/ and create a project `Margin Notebook` (reuse V3 project/client if already connected).
2. APIs & Services → Library → Google Drive API → Enable.
3. Google Auth Platform → Branding: app name, support/developer emails. Audience: External for personal Gmail; add your own account as test user if testing. Data Access: add `https://www.googleapis.com/auth/drive.file` (app-created/authorized files only). Follow Google's consent and verification rules if publishing to others; testing authorization can require renewed consent.
4. Clients → Create client → Web application. Authorized JavaScript origins: `https://OWNER.github.io` (no `/margin-notebook/`, no trailing path). The app uses Google's popup token model; no redirect URI or client secret is needed for the supplied flow. Client ID is public configuration, not a secret. Never paste the client secret into the frontend.
5. Copy the `...apps.googleusercontent.com` client ID. Open deployed Margin from the iPad Home Screen → Connect Drive → paste ID → Connect/reconnect → choose your account and approve. Use the same client ID and account on every device. Popup issues may require Safari or browser permission changes; reconnect in the installed app, since Safari and standalone storage may differ.
6. Write a test note and a test POC scratchpad entry, then Connect Drive → Sync now. Wait for confirmation. Check the `Margin Study Notebook` folder in Drive for JSON page files. On a second device/browser open the same site, connect using the same client/account, and verify both notes and POC scratchpad restore. This is essential before trusting long-term data.
7. Google Drive free storage is up to 15 GB shared with Gmail and Photos. Margin uses IndexedDB for immediate local save and Drive sync every 45 seconds while open, online and authorized. No sync after app close; expired token requires user interaction to reconnect. If offline or Drive is full, local changes remain pending, and you should export a backup. Use Save & share → dated Google Drive archive and periodically download a full backup to another location. No provider guarantees permanent storage. Full Java/Spring IDE projects are **not** automatically uploaded to Drive; they are kept by git commit/push in the separate private repo.

## 4. Quick Run beta (optional)
In a POC Development tab type a public class Main (default package, one file) and optional stdin. Quick Run opens a separate page; the draft is handed off in a URL fragment, which is removed when loaded. Very large drafts must be pasted manually. The hosted page downloads CheerpJ 5.0 from the vendor CDN only when you press Compile & run. The bundled Java bridge uses the actual JavaCompiler API; captures output and errors. It is not a secure sandbox, and external JavaScript shares the site origin. Only use trusted personal code; don't put credentials in it. No guarantee of execution limits or offline runtime. Close the tab if stuck; avoid System.exit, infinite loops or background threads. Copy output back into the saved experiment log. Browser mode is not cloud computation; it is optional and does not consume Codespaces hours. Full IDE is always cloud-only. CheerpJ community license is for eligible personal/educational projects; credits included. If the runtime is incompatible with Safari, use Codespaces for all Java work. The helper passed native OpenJDK tests but the external browser runtime was not executed here. Quick Run is intentionally disabled in the portable review file.

## 5. Acceptance tests before real notes
- Open deployed PWA, draw with Pencil, switch Notes/POC, paste image and reload. Verify save in installed app.
- Type code + stdin + output in Development; switch to a different topic and verify isolation; reload and verify restoration.
- Export full backup and restore into review file. Verify both writing and code.
- Connect Drive and verify a note and code draft restored on a different device. Verify dated archive download and recovery.
- Launch Codespaces from a POC; confirm two-core machine, scaffold twice (second run preserves files), run Java, build/test Spring Boot, open private port 8080. Commit/push and stop. Verify free usage/budget.
- Optional browser runner: compile public class Main with `System.out.println(42);`; then invalid syntax. If either fails, use Codespaces. Do not confuse copied sample output with real compiler output.

## References
- GitHub Codespaces quickstart: https://docs.github.com/en/codespaces/quickstart
- Codespaces resume links: https://docs.github.com/en/codespaces/setting-up-your-project-for-codespaces/setting-up-your-repository/facilitating-quick-creation-and-resumption-of-codespaces
- GitHub billing: https://docs.github.com/en/billing/concepts/product-billing/github-codespaces
- Free included usage: https://docs.github.com/en/billing/reference/product-usage-included
- Java dev containers: https://docs.github.com/en/codespaces/setting-up-your-project-for-codespaces/adding-a-dev-container-configuration/setting-up-your-java-project-for-codespaces
- Google Drive JavaScript quickstart: https://developers.google.com/workspace/drive/api/quickstart/js
- Google token model: https://developers.google.com/identity/oauth2/web/guides/use-token-model
- CheerpJ: https://cheerpj.com/docs/overview and https://cheerpj.com/docs/licensing.html

## Verification status
Eight Node tests passed (catalog, handwriting erase, backup validation, conflict ancestry, all stable project paths, repo/URL validation, code persistence data format, handoff encoding). Isolated Chromium review tested Development tab, topic isolation, scratchpad data, backup/restore and intercepted launch target. Java helper compiled and executed with native OpenJDK, including stdin/output and error paths. The private repo generator produced a Java project, which compiled and ran; repeating scaffold preserved files. Live HTTP(S) browser navigation was blocked by the test environment, so actual IndexedDB reload, PWA install, Google Drive, CheerpJ CDN, remote Codespaces/extension provisioning, Maven dependency build, Docker and physical iPad behavior are not verified. User acceptance checks above are necessary.
