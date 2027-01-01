# Website reorganisation and EV Revival Local preservation

Status: prepared for owner review; **NO-GO for deployment until the release gates below are satisfied**. No merge, deployment, DNS/Pages setting change or additional paid service is authorised or performed.

## Authoritative baseline and archive

| Repository / domain | Verified main and latest Pages deployment commit | Feature branch |
|---|---|---|
| `xstajayx/jworldcreations` / `jworldcreations.com` | `005caf170dde07acc6b8cce65fea576f3006e50f` | `feature/project-hub-local-retirement` |
| `xstajayx/ev-revival-web` / `ev.jworldcreations.com` | `3906467b4cf5ec54105902ab7e6f69863824ade0` | `feature/local-only-cloud-retirement` |

No applicable AGENTS.md files were found in the workspace or either checkout. Both checkouts started clean from the specified `main` branches. No unrelated repository was changed.

Both repositories have the identifiable branch **`archive/pre-cloud-retirement-2027-01-01`**. Each archive has an empty `[skip ci]` commit whose file tree exactly matches its original main commit and whose parent retains that original history. No original pages are permanently deleted. Archives are not deployed.

## Changes

JWorld Creations now provides an accessible, mobile-friendly project hub with consistent navigation and five existing public projects. Silent Hello uses the owner's existing URL; Darts Master and Overrun retain their existing public store links. Message Media Space's repository is public and its existing source identifies the linked GitHub Pages URL. No unreleased project or empty media page is exposed. The README documents how future publicly released media can use the existing cards. Legal, ICO, business-disclosure and contact information are retained; private business details are not committed or included in review screenshots.

EV's homepage directs visitors to the unchanged `/ev-revival-local.html` URL, with a visible fallback link. Former Cloud pages show a simple closure notice and a link to Local/JWorld. New Local support, about, terms, privacy and browser-storage pages replace claims about an active hosted service. Closure does not claim retained Cloud data was deleted or remove statutory rights. The original legal text remains in Git history/archive. Existing application/third-party licences and compliance materials remain unchanged.

The protected installer HTML still has its historical static header and a sentence distinguishing Local from a hosted subscription. To preserve its bytes, website-shell JavaScript replaces that navigation and adds an explicit Cloud-closed note; original fallback links lead to closure notices. This is the only deliberate shell change affecting the installer page. No installation, chip, capacity, consent, erase, firmware validation or flashing code was changed.

The obsolete Cloud troubleshooting JSON remains preserved in Git but is excluded from the Pages artifact. There are no new login/registration forms, subscription actions, Firebase calls or Railway dependencies in the published website flow. The PWA manifest now identifies Local. `404.html` handles unknown and nested old URLs with root-relative Local/JWorld links.

## Cloud URLs archived and retired

These existing paths remain present as noindex closure notices:

- `/app.html`
- `/billing.html`
- `/charger-online.html`
- `/error-help.html`
- `/faqs.html`
- `/features.html`
- `/innogy-charger-setup.html`
- `/login.html`
- `/ocpp.html`
- `/pricing.html`
- `/refunds.html`
- `/subscription-terms.html`
- `/vestel-alternative-app.html`
- `/vestel-charger-error-help.html`
- `/vestel-charger-help.html`
- `/vestel-charger-scheduling-guide.html`
- `/vestel-charger-wifi-setup.html`
- `/vestel-ev-charger-app.html`

The old homepage is replaced by a Local redirect; old about/support/legal/offline pages are adapted to Local and closure/privacy obligations. `/cloud-closed.html` and `/404.html` provide explicit notices. Sitemap entries cover active Local/legal/support content only. Retired pages remain crawlable so search engines can process `noindex`; no immediate search-removal guarantee is made.

## ESP32 integrity

Before and after development, SHA-256 was calculated for **79 source files**: the existing installer HTML, every file under `ev-revival-local/`, firmware/vendor/compliance/release/hardware tooling, the root installer stylesheet, icons and attributes. All match byte-for-byte. See `preservation/esp32-baseline.json` and `preservation/esp32-after.json`; `node tools/check-preservation.mjs` enforces the snapshot.

A baseline public build and final public build also contain **59 protected published files**, including the two generated readable licence pages. Their hashes match byte-for-byte (`preservation/published-before.json` and `preservation/published-after.json`). Local HTTP downloads of all 59 were verified against their file hashes.

| Critical unchanged item | SHA-256 before and after |
|---|---|
| Installer HTML | `ef0a161ed464f77337adc800308596c8134ec856d50f29496b9466c8f9faa0a3` |
| Factory firmware, 1,702,160 bytes | `68545af13435c7f508f4f82261f364eef27ba067e196d22b17a8b351196a06ec` |
| Compliance ZIP | `af976ce62d669e78d1454575a34bbf63d67a06a9ca0ad672525fe746ff31e064` |
| Firmware manifest | `ed42d80961178612ee3be93a13fbad4a39c4095f4f8804ec6f19eca92229a0205` |
| Flashing script | `db2730f0216b3c85e3c2ad227875eaed414243f1fe77c7b86ad33ee474f25c8a` |
| Vendored ESP Web Tools | `11191a0df01df5b9519786766911428ca93ad7d7fcfa77328b9c9f30ab01f18f` |

The shell `script.js` is intentionally outside the immutable snapshot: its navigation/chatbot/cache-registration responsibilities change for retirement. It is not used to alter firmware or device behavior. The underlying installer dependencies, guards, safety warnings, approved release and corresponding compliance materials remain frozen.

## Regression evidence

- Both existing public builds complete locally, with disclosure disabled for review. The approved secret-based disclosure mechanism is retained; no secret value was read or emitted.
- Existing firmware/compliance integrity checker passes. Existing 16 firmware guard tests and four retirement-worker tests pass.
- Chromium checks desktop/tablet/mobile widths 1440, 768 and 360: no horizontal overflow or page errors; menu open/Escape and in-page link close behavior, keyboard navigation, Local/JWorld links and no-JavaScript hub navigation pass.
- The homepage reaches the existing installer directly; both hardware/data-loss confirmations are still required. Wrong chip/capacity and a truncated firmware response are rejected. Browser Web Crypto verifies the actual approved binary under a locally intercepted HTTPS URL. No USB flashing or device changes occur.
- All published Local firmware, manifests, software-licence/compliance files and images are served locally and hash-checked. Internal page, asset and anchor links are checked in both artifacts: **89 hub links and 367 EV links**. Structured results are in `docs/evidence/website-checks.json`.
- Actual previous-service-worker upgrade test seeds an obsolete Cloud cache, activates the retirement worker, verifies old EV caches disappear while an unrelated cache remains, then confirms offline navigation returns closure rather than old Cloud content. The worker never caches/intercepts protected installer or download requests and never reloads a flashing tab.
- Old already-open/offline documents cannot be remotely recalled. A browser must reconnect and let the worker update/refresh; no unrelated browser storage is cleared.
- Local browser layout flows make zero unexpected external requests. The independent installer needs neither Railway nor Firebase. Physical ESP32/charger testing was unavailable and remains an owner verification requirement.

## Deployment configuration, advertising and outstanding risks

Read-only GitHub API checks match both Pages deployments to the baseline main commits above. JWorld Pages reports **legacy branch publication from main** and **HTTPS enforcement off** despite an existing approved-disclosure Actions workflow. EV Pages reports **workflow publication from main**, HTTPS enforcement on. CNAME values and deployment workflows were not modified. Before release, the owner must approve aligning JWorld's Pages publishing mode with the existing disclosure build, confirm private settings and verify HTTPS. Do not infer HTTPS is broken from the enforcement flag; live transport could not be checked here.

No advertising-verification files or publisher tags present in either baseline source were removed or edited. No verification IDs or trackers were added, and Message Media Space and the app repositories were not modified. However, live `/ads.txt` and `/app-ads.txt` checks on both custom domains, public project URLs and live downloads were blocked by the development environment's HTTP policy (403 tunnel denial). A request to allow the public hosts did not complete; **this is not evidence that the public endpoints are down**. Existing advertising verification outside the repository is unverified. The owner must check it against the current site before publishing; preserve any existing verification content through the approved artifact if it exists. Do not invent or copy another project's publisher record.

No Railway, Firebase, Stripe/subscription, retained database volume, paused automation or other domain settings were touched. The Railway Hobby subscription remains untouched. No paid services, dependencies, runners or infrastructure were introduced. Feature/archive commits use `[skip ci]` to avoid unnecessary hosted Actions rebuilds; focused local evidence replaces duplicate runs during review. Any required hosted check/publish must be arranged at an explicitly approved release, within the renewed free allowance.

## Release recommendation

**GO for code/content review. NO-GO for merge/deployment now.** Required owner gates: approve both coordinated PRs and the release order; resolve the JWorld Pages/disclosure/HTTPS configuration mismatch; verify live project URLs, installer/compliance downloads and advertising files; and perform or explicitly assess the outstanding physical board/charger check. The exact protected bytes and Local URL must be rechecked immediately before release. No backend reactivation is required or authorised.

Suggested approved release order: EV site first (verify Local URL, downloads, closure URLs, cache update), then JWorld hub (verify all project links and legal/disclosure pages). Both old and new hub links use the same preserved Local URL, so order does not require a broken-link window. Do not merge either PR until explicit approval: current main publication can deploy automatically.

Rollback is an owner-approved website-only operation: preserve the Local package/hash set and prior release artifact. Restoring the full archived EV site would republish retired Cloud instructions, so prefer correcting the static shell or closure pages forward. Never restore archived content or reactivate backend services automatically. Changes to the shared shell should remain independent of firmware releases.
