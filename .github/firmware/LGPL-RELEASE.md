# EV Revival Local release review • 17 November 2026

## Distribution

For the ESP32-2432S028 release the installer and ZIP share the same
public Pages site. LGPL 2.1 §6(d) calls for equivalent access from the
same place to the §6(a) materials. Keep both links available together
for as long as that firmware is offered. A new version needs its own
matching kit. No §6(c) offer is proposed. Do not substitute the full
development archive, debug ELF or factory image for the relinkable objects.

The owner describes development with Codex using existing libraries.
Review of the 12 archived application files found no identifiable upstream
OCPP application. “Mini OCPP” alone does not establish derivation. Earlier
application history remains unconfirmed. The application terms reserve
redistribution rights and allow personal modification and reverse engineering
to debug those modifications. Third-party rights remain separate.

## Evidence for PR 42

* Original factory SHA-256 matches approved-releases.json and archived image.
  Embedded ELF digest matches the archived ELF. The three application objects
  were rebuilt privately with the archived project and debug sections removed.
  They are relocatable, not extracted from the linked executable.
* Exact framework and WebSockets inputs came from the corresponding archive.
  The Espressif 3.3.12 SDK ZIP SHA-256 was
  4efd0f654c860b018e0ca2f858042ea6a78d8c2d57eef790b0d480d63bb56edc.
  SDK revision manifest, sdkconfig and sections.ld matched the archive.
  Selected SDK archives and header trees support the tested configuration.
  The kit includes esptool source and setup fetches the external Linux
  cross-compiler and Python dependencies. It is not an offline toolchain.
* ZIP SHA-256 af976ce62d669e78d1454575a34bbf63d67a06a9ca0ad672525fe746ff31e064.
  Zip integrity and 2,252 internal hashes checked. No application source tree,
  ELF, map, full release archive or known credentials found. Review cannot
  guarantee secrecy of compiled constants, embedded web content or symbols.
* Clean x86-64 Linux rebuild from extracted kit using setup.sh and relink.py
  without application source. The same 9,962 distinct sized symbol names
  were found by nm -S. Size differences remain in readSerial, VFSImpl::open,
  TFT_eSPI::drawChar, IPAddress::fromString6 and _spiFrequencyToClockDivWithSource.
  The Linux application image was 1,636,400 bytes versus 1,636,624 originally.
  See the [instruction and segment comparison](../hardware/README.md)
  for the 224-byte difference. No missing material is indicated.
* Separate volatile writes were inserted into WebSockets::clientDisconnect
  and Arduino app_main with the other library restored. Each corresponding
  probe was present alone in the linked ELF. All three ESP32 application
  images passed esptool checksum and hash validation at entry 0x40081e94.
  These SHA-256 values are observations, not approved installer pins.

| Test image | SHA-256 |
| --- | --- |
| Baseline | 89e55d37b813d16b9218d70268e0b4e11190766a75d6d3c9e3ed54bbe557af59 |
| WebSockets only | 15c22bd827fc83fc9de983f3569bd1aa4269a66db4e5d4aeb0576c74f5c9244c |
| Arduino only | 7a60d497170275ce229eb9f3bac5253b09b658539ccf4470b7dede0b1e62eec1 |

## Release checks and historical review

The [isolated installer and checklist](../hardware/README.md) cover
the voluntary hardware tests. They are separate from the obligation
to provide equivalent access to corresponding relinking materials.

1. Verify on an isolated compatible board with a backup. Check boot, screen,
   touch, Wi-Fi setup, local dashboard, simulated OCPP connection, reconnect
   and persistence after power cycling. Do not install instrumented images
   on production equipment. The installer continues to serve only the approved binary.
2. Check live anonymous access, content length, hashes and cache behaviour
   after any approved publication. The built site passed local HTTP checks
   for all 41 panel links at 360, 768 and 1440 pixels. Of 25 external SDK
   reference URLs, 23 returned HTTP 200. Creative Commons and Espressif docs
   were proxy-blocked, as was the live domain. Licence copies are local.
   [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
   include 1 GB per site and a soft 100 GB monthly bandwidth limit shared
   by the entire site. Check hosting terms separately for commercial activity.
3. Inventory previous versions, dates and delivery channels, including devices
   supplied directly. Preserve prior terms and evidence of access. The earlier
   public archive was removed. Provide missing materials to affected recipients,
   honour any actual past written offers for their full term and seek advice
   on past gaps or required permissions. §6(d) for new downloads does not
   retroactively cure omissions or automatically cover physical distribution.
   No published §6(c) promise was established in this review.
4. Verify redistribution rights for any additional SDK components and each
   release. Confirm that the external host tools and object-based kit meet
   §6(a) for the intended users. Preserve original notices and third-party
   modification rights. A successful link does not establish legal compliance.
