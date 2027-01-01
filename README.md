# EV Revival Local project website

Static project website for https://ev.jworldcreations.com. The homepage directs visitors to the existing `/ev-revival-local.html` ESP32 project and browser installer. EV Revival Cloud is retired; the public site offers no Cloud login, subscription, billing, hosted charger management or Cloud OCPP setup.

## Protected Local project

Do not edit the installer HTML, `ev-revival-local/` tree, pinned firmware, manifests, vendor bundle, hardware checks, warnings, licence/compliance files or release tooling as part of website work. The root installer stylesheet and icons are preserved too. `preservation/esp32-baseline.json` records all 79 protected source hashes from `main` commit `3906467b4cf5ec54105902ab7e6f69863824ade0`; `esp32-after.json` records the identical post-change hashes. Published-artifact manifests also cover the generated licence pages.

The root `script.js` is the **website shell**, not the flashing implementation: it updates navigation, removes the old Cloud troubleshooting chatbot and registers the retirement worker. It contains no charger control or firmware writes. Flashing behavior remains in the unchanged Local files.

```sh
node tools/check-preservation.mjs
node .github/firmware/check.mjs
node .github/firmware/integrity.test.mjs
node tools/service-worker.test.mjs
```

Run from this repository. These focused checks require no paid services or firmware rebuild. The existing release process remains in `.github/firmware/RELEASE-PROCESS.md`; do not create a new firmware release for this website change.

## Build and local review

```sh
node tools/build-public.mjs /absolute/path/to/an-empty-output-directory-outside-this-repo
```

The build copies the Local package unchanged and generates the existing readable licence pages. It omits the obsolete Cloud troubleshooting data. Review artifacts omit personal business disclosure by default. Existing approved release settings use `JWORLD_OPERATOR_NAME`, `JWORLD_BUSINESS_ADDRESS` and `JWORLD_PUBLISH_DISCLOSURE=1`; keep values private. Nothing in this change modifies the established disclosure mechanism.

For browser regression, build the coordinated JWorld hub into another empty directory. With existing Python Playwright and Chromium installed, run:

```sh
python tools/website-regression.py --hub /absolute/path/to/hub-build --ev /absolute/path/to/ev-build --evidence /absolute/path/to/private-evidence --old-worker /absolute/path/to/previous-sw.js
```

Obtain the previous worker from the archive branch (`git show archive/pre-cloud-retirement-2027-01-01:sw.js`). Browser checks use loopback servers and local-file HTTPS interception; no physical USB device or production backend is contacted.

## Archive and release

Original site: `archive/pre-cloud-retirement-2027-01-01`, with a file tree identical to the verified production baseline. No original page path is deleted. Retired Cloud URLs serve noindex closure notices; unknown URLs use `404.html`. The retirement worker clears only old `ev-revival-v<number>` caches and does not cache or intercept the installer, firmware or compliance files. An already offline browser can retain old content until it reconnects and updates.

See `docs/WEBSITE-REORGANISATION.md` for the coordinated report, URL inventory, checksum evidence and release gates. Feature/archive commits deliberately skip hosted CI to avoid duplicate rebuilds; all checks above run locally. An owner-approved release must explicitly arrange the required CI/build and Pages publish from `main`. Do not merge, deploy, change DNS or reactivate any retired infrastructure without approval.
