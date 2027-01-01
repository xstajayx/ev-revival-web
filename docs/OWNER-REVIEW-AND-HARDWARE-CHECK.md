# Final review and owner hardware check

Applies to JWorld Creations PR #5 and EV website PR #45. Checked 1 January 2027. **Neither PR is approved for merge or deployment.** No firmware, flashing code, hardware configuration or device behavior was changed.

## Review previews

The exact existing tested artifacts are running as private development review servers, with restart-on-wake:

| Proposed site | Server port | Review entry path | Site path |
|---|---:|---|---|
| JWorld Creations | 3000 | `/_review/` | `/` |
| EV Revival Local | 3001 | `/_review/` | `/ev-revival-local.html` |

Both ports respond on this environment's loopback and network interface. The review entries include the previously tested desktop/mobile screenshots and links to the proposed sites. Review files are outside the Git repositories, and are not part of the production build. Private operator/address disclosure is deliberately omitted from these review builds.

**Owner-accessible interactive URLs are not yet available.** The preview-discovery integration exposes no usable HTTP portal URL and reports the older encoded environment identifier. Do not treat the Cloud computer's localhost as a link that works on your computer or phone.

To expose the ready servers, open this chat's **Edit Environment → HTTP Previews**, add **3000** and **3001**, retain other ports, press Enter, then **Apply → Apply to this chat**. The Cloud preview tool cannot add these ports. Once applied, use the exact authenticated HTTPS URLs supplied by the environment, with `/_review/` appended. Open each on your desktop and phone; no public deployment is needed. If discovery still reports the older environment, provide the two generated preview URLs from that panel rather than inventing a hostname. Never include access tokens or credentials.

Review these points:

1. Hub homepage and project directory show the five existing projects, with no unfinished media section.
2. Desktop/mobile navigation, menu dismissal and Local/JWorld links are clear.
3. EV's homepage reaches the existing Local installer; the old Cloud routes show closure notices.
4. Software licences, compatibility instructions, data-loss warnings and recovery guidance remain available.
5. On mobile, review presentation and navigation only. USB flashing requires a supported desktop browser.

### Important: the preview is not a flashing host

The unchanged firmware integrity code pins the approved image to `https://ev.jworldcreations.com/`. A different preview origin must not be allowed to flash by weakening that protection. Its presentation/consent UI can be reviewed, but an attempted firmware preparation from a preview hostname is expected to fail closed. Do not edit a manifest, rewrite the pinned URL, disable verification or use raw GitHub downloads as a bypass. Use the existing canonical HTTPS installer for any owner-controlled physical installation check.

## Verification completed without repeating passed suites

- Existing PR heads and tested artifacts match. Prior 360/768/1440 browser, 16 firmware guard and four cache-test evidence remains applicable; the full suites were not rerun unnecessarily.
- All **79 protected source hashes** and **59 protected published hashes** match their original snapshots again.
- All **18 closure URLs** returned the expected notice, noindex directive and Local link from the running review server. This verifies the proposed release; those changes are not deployed on the custom domains yet.
- Remote archive branches `archive/pre-cloud-retirement-2027-01-01` match the complete original trees. All **8 JWorld** and **29 EV** original tracked HTML files remain preserved.
- Eight critical files downloaded from GitHub's public raw-content host match their frozen hashes: installer HTML, manifest, flashing script, integrity module, vendor bundle, factory image, compliance ZIP and download checksum file. The image is 1,702,160 bytes; the compliance ZIP is 20,920,500 bytes. This proves repository-hosted bytes, not custom-domain Pages delivery.
- JWorld's GitHub-managed certificate is approved for the apex and www domain, expiring 7 March 2027. EV's certificate is approved, expiring 3 March 2027. These are GitHub metadata findings, not a direct browser TLS/redirect test.

Structured results: [final-release-checks.json](evidence/final-release-checks.json). Original checksum inventories remain under `preservation/`.

## Hosting, advertising and disclosure findings

| Check | Finding / remaining action |
|---|---|
| Custom-domain mapping | Pages CNAME values match the existing repository CNAMEs. No domain/DNS value was changed |
| JWorld publishing | Still legacy publication from `main`; the intended approved-disclosure build is in the existing Actions workflow. Owner must approve a coherent release configuration before merge |
| JWorld HTTPS enforcement | Reported off. Certificate is approved, but actual HTTP→HTTPS behavior could not be tested. Owner must verify and approve enforcement |
| EV publishing / HTTPS | Workflow publication from `main`, HTTPS enforcement on, certificate approved |
| Direct DNS health | GitHub health endpoint returned 403; not verified. This is not proof of bad DNS |
| Current disclosure-secret presence | GitHub metadata endpoint returned 403. Secret values were not requested or read; presence remains unverified |
| Public disclosure rendering | Custom-domain HTTP access is blocked by the development network, so current operator/address rendering is not verified. Empty private review disclosure is intentional, not a release artifact |
| Advertising verification | No baseline root ads/app-ads files or verification markers were changed. Actual custom-domain advertising files remain unverified, so preserve any existing live content before publishing |
| Hosted project links / Pages downloads | Custom-domain checks remain blocked by the development HTTP policy. GitHub-source checks passed, but cannot substitute for Pages-origin checks |

The development-network access request initially could not execute because approval review hit a usage limit. A retry after its stated retry time did not complete confirmation. No settings changed. The 403/tunnel failures are **not evidence that the public sites are down**.

If enabling the remaining read-only checks, retain existing GitHub/package grants and allow the required public hosts in this chat's restricted internet settings: `jworldcreations.com`, `www.jworldcreations.com`, `ev.jworldcreations.com`, `silenthello.co.uk`, `www.silenthello.co.uk`, `xstajayx.github.io` and `play.google.com`. Apply to this chat. No production setting, subscription or paid service needs to change for these reads.

In GitHub, verify the presence of repository secrets **JWORLD_OPERATOR_NAME** and **JWORLD_BUSINESS_ADDRESS** without sharing their values. Retain the approved release flag **JWORLD_PUBLISH_DISCLOSURE=1** in the workflow. The approved build must render the authorised legal name and address only in Business Information, with existing contact/privacy rights retained. Do not publish the review artifact or put private details into source, screenshots, logs or PR comments.

Before release, check `/ads.txt` and `/app-ads.txt` on both current domains from your browser or an authorised connection. If any existing verification record is present, preserve its exact approved content in the release. Do not invent a publisher ID or copy one from another project. Check all five project destination links and the canonical firmware/compliance downloads. Keep current CNAMEs and unrelated project/domain settings unchanged.

**Do not dispatch the old “Verify published Local downloads” workflow for this review.** Its unchanged protected `verify-live.py` also probes the retired Cloud app. That check was intentionally not run. Use the Local-only checks described here; any later change to that frozen verification tooling requires its own review. No Railway service or Firebase authentication should be reactivated.

## Straightforward hardware verification

### First: non-destructive UI review

1. Use desktop **Chrome or Edge**, not a phone/Safari/Firefox, and open the existing canonical [installer](https://ev.jworldcreations.com/ev-revival-local.html#install).
2. Read the supported model and warnings. The board must be **ESP32-2432S028 / ESP32-32E, 4 MB flash, ILI9341_2 display and XPT2046 touch**. Similar-looking boards are not sufficient. Chip/flash checks cannot physically certify the display and touch controller.
3. Without clicking Install, confirm that the button is disabled initially and with only the hardware box ticked. Tick both confirmations only to inspect the enabled state, then untick data-loss confirmation and check that it disables again. This UI-only check needs no USB connection and does not write to the device.
4. Open Need help and Software licences & downloads. Confirm the approved version is **2026-11-17**, and the displayed firmware SHA-256 is:

   `68545af13435c7f508f4f82261f364eef27ba067e196d22b17a8b351196a06ec`

If you need to preserve the current controller's settings and cannot safely reinstall, **stop at the UI review** and record physical flashing as not tested.

### Only if you choose a full installation test

This is a fresh installation, not a settings-preserving update. It can overwrite Wi-Fi details, RFID tags, schedules, PINs and history even if full erase is not selected. No instruction here authorises the assistant to connect to or alter your hardware.

1. Use your existing spare compatible board, or a non-critical maintenance window after saving anything needed. Disconnect the controller from any live charger/vehicle test path; use USB data/power on a bench. Do not open mains-powered charging equipment. Connecting USB may reset a controller, so do not test a device currently needed for charging.
2. Save available exports and record settings privately. Close serial monitors/other programs using the board. Connect with a known USB **data** cable.
3. On the canonical HTTPS installer, confirm the exact hardware and possible data loss. Click the existing Install button, choose the correct test board's USB port and follow its confirmation dialog. Use only the current approved build. Do not use archived A/B/C bench variants, alternate firmware or manual tools to bypass the browser checks.
4. Keep power/cable connected until installation reports completion. If hardware, checksum or download verification fails, stop and record the non-secret error; do not bypass it. Use the page's existing BOOT/RESET recovery instructions only if needed. Full erase is a last resort and deletes all saved data.
5. Disconnect in the browser, unplug/replug USB and confirm normal boot, readable display, correct touch response and the on-device setup flow. Use the controller's existing Router or Direct Wi-Fi instructions for a safe local test; configure phone access on the controller as documented. Do not enter a Cloud URL or reactivate a backend.
6. Check local phone access and that the controller remains usable after a normal power cycle. A bench pass does not certify electrical safety or live charging. Restore/review your saved configuration before relying on the controller, and use a qualified installer for any charging-equipment work.
7. Record PASS/FAIL/NOT TESTED for model compatibility, browser consent, firmware verification, installation completion, boot/display/touch, local phone access and power-cycle behavior. Report the firmware version, browser version and non-secret errors only; do not share serial numbers, PINs, RFID credentials or Wi-Fi passwords.

Physical board/charger testing remains an owner action. No hardware test has been claimed as passed by this review.

## Release decision

**GO for review of the prepared artifacts; NO-GO for merge/deployment.** Owner-accessible preview URLs must first be enabled and reviewed; live domain/project/download/advertising and disclosure checks must be completed or explicitly assessed; JWorld publication/HTTPS configuration must be approved; and the owner must assess the physical check above. Approval of preview access is not approval to merge or deploy.

Nothing was merged, deployed or reactivated. Existing domains, archives, legal source, the retained database volume and Railway Hobby subscription are unchanged. No additional paid service or GitHub Actions run was introduced for these checks.
