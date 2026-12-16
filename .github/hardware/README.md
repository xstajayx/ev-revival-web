# PR 42 • isolated ESP32 hardware test

**Bench testing only.** [Download the spare-board ZIP](https://raw.githubusercontent.com/xstajayx/ev-revival-web/codex/local-licence-restoration/.github/hardware/PR42-spare-board.zip)
and extract it. Read [CHECKLIST.txt](CHECKLIST.txt). On a computer with
Python, open a terminal in the extracted folder and run
`python -m http.server 8420 --bind 127.0.0.1` (Windows also supports
`py` when installed). Open http://127.0.0.1:8420/START.html in desktop
Chrome or Edge. Ctrl+C stops it. Direct local opening may also work
where browser policy permits. The template bench.html in Git lacks
the embedded images. Use START.html from the ZIP.

Use the spare 4 MB ESP32-2432S028 with ILI9341_2 and XPT2046 only.
Disconnect other serial devices and production equipment. Back up first.
Each installation completely erases flash. The simulator sends OCPP 1.6
BootNotification, StatusNotification and Heartbeat to a user-entered LAN
IP on port 9000 using /ocpp/BENCH42. It does not start a transaction.
The simulator computer's LAN IP must be saved as the charger IP on the
board. Give the simulator the board's IP. No cloud service is required.

## Identity and isolation

The Pages build copies neither .github nor its subdirectories.
No production manifest, pin, site file, compliance ZIP or firmware changed.
The ZIP includes local ESP Web Tools, hardware and erase gates, the existing
compliance ZIP, source changes for both probes and [relink notes](MATERIALS.txt).
The prefix is the first 65,536 bytes of the approved factory image. The
app starts at 0x10000 and fits the 0x1e0000 app0 partition. Write the
complete test image at zero only via the dedicated installer.
To reproduce packaging from the three verified application binaries run
`python pack.py /path/to/test-images` in this directory.

ZIP SHA-256: 87d622d138417bfc23ca32f77eb37e1580d8a540820f4945fd98687fb3739aef

| Run | Bytes | Complete test image SHA-256 |
| --- | ---: | --- |
| A • baseline | 1701936 | 730f1cf251639436b0e5ab609eb52adfbf3a32d83ed6aa1d9a69effd36508b5d |
| B • Arduino app_main probe | 1701952 | 43074d429cd0abdeddd9f9c5a74c60b8d6af441a2e7fb228c1fb131655c26593 |
| C • WebSockets clientDisconnect probe | 1701952 | 3060d5569c3cea891f64614bcd290a421f46040a81d0cbae12a9c97cad65b62f |

ZIP integrity and all seven member hashes passed. Chromium over loopback
prepared all three manifests and verified the full image hashes. Mocked
loader checks rejected a different chip, 8 MB flash, missing full erase,
wrong manifest and incorrect digest. Two simulated OCPP exchanges with
mock replies passed including disconnect and reconnect. Local file
navigation was blocked by the managed browser. Actual USB flashing, network
and board behaviour remain untested. The probes are internal volatile
writes. A passing screen check cannot prove those instructions executed.

## What changed in the baseline rebuild

Compared the original ELF identified by the factory descriptor with the
clean Linux relink ELF (SHA-256 aca873be7cb12feb6aa886001566db1c15376f1bddc55286ea030b2d8898a869).
Used Xtensa GNU nm -S and objdump -D, walking from each function entry
and decoding reachable branch destinations separately to avoid interpreting
padding as instructions. Normalised narrow encodings, equivalent register
moves and padding. Compared ordered calls and branch/call/return graphs
after following direct jumps and collapsing straight-line runs. These
matched for all five functions, including 66 call sites in total.

| Function | Original → Linux bytes | Calls | Observed difference |
| --- | ---: | ---: | --- |
| readSerial | 262 → 266 | 7 | Narrow vs wide instructions and a jump to the next block replaced by fall-through. Same serial calls. |
| VFSImpl::open | 682 → 690 | 22 | Extra load and store of the same stack word at frame offset 44. |
| TFT_eSPI::drawChar | 5658 → 5710 | 32 | Five stack self-copies at offsets 108, 116, 120, 124 and 128 plus temporary register reuse. |
| IPAddress::fromString6 | 849 → 881 | 3 | Three stack self-copies at offsets 28, 32 and 36. |
| _spiFrequencyToClockDivWithSource | 606 → 626 | 2 | Two stack self-copies at offset 32. |

The functions grew 116 bytes in aggregate. The flash code segment grew
124 bytes including placement outside those symbol lengths. Read-only
data fell by 352 bytes. Thirteen diagnostic path strings matching _ll.h,
TFT_eSPI_ESP32.c or esp32-hal-uart.c alone fell from 969 to 615 characters.
This is consistent with shorter build paths and alignment. It does not
attribute every byte to a particular compiler flag. The two IRAM segments
shifted their split by 352 bytes with unchanged combined size. The trailer
including padding grew by four bytes. Thus −352 + 124 + 4 = −224 bytes.
Both application entry points are 0x40081e94.

No removed operation or missing corresponding material is indicated by
these differences. The observed stack copies preserve the stored value.
Timing and layout can vary. This static comparison is not a proof of
equivalence or an exhaustive test of IPv6, SPI or filesystem operations.
A byte-identical build is not a condition in LGPL 2.1 §6.

## Distribution review

The [release evidence](../firmware/LGPL-RELEASE.md) records the independent
relinks. For the planned same-site download the §6(d) mechanism is
technically demonstrated in the built site. Full assessment of access
on the live host depends on approved publication. Keep notices, LGPL
texts, matching library source including changes, usable application
objects and necessary data and utilities available with equivalent
access at the same place as each offered executable. Preserve own-use
modification and debugging rights. The kit uses public external host
compiler and Python prerequisites. It does not promise offline operation.
The spare-board ZIP also includes those relinking materials and the
modified library files. No request process or new written offer applies.

A live anonymous download check is evidence of access. Hardware testing,
bitwise reproduction and separate legal review are quality or assurance
measures, not additional §6(d) conditions. Past distribution gaps and
any actual earlier promises require separate fact-specific review.
Publishing this PR cannot by itself establish past compliance. No
previously issued written offer was identified.
