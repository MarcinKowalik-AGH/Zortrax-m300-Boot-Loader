# M300Boot 1.6.1 — SD installer hotfix candidate

**Permanent BOOT stays 1.6, byte-for-byte identical. The SD intermediary is 1.6.1.** This is an offline-tested prerelease for known OEM v3 on classic M300, not a physical qualification. Do not use on OEM v2 or converted M200 boards.

## Fixed

The OEM source blank-area check incorrectly spanned 0x0803A000–0x0803EFFF. The real reserved interval is 0x0803A000–0x0803DFFF, and 0x0803E000–0x0803FFFF belongs to retained service data/NVM/factory records. A normal active NVM page caused false error 104. The new installer checks only 0x4000 bytes at 0x0803A000. No ownership, erase or write range has been expanded. The session guard still covers 0x0803D000–0x0803FFFF; changes after capture stop installation. The known source and original 4 KiB launcher are still required.

A native C model reproduced the old refusal and confirmed the fixed installer accepts the same privately supplied HW05 backup and preserves the launcher, application and complete protected tail exactly. Synthetic tests cover both NVM pages, boundaries, nonblank reserved bytes and changed data during the session. No private dump, personal identity or keys are published. Physical installation has not been tested.

## Downloads

- [FACTORY OEM v3](firmware/v1.6.1/M300Boot_v1.6.1_SD_FACTORY_OEMV3.zip)
- [UPGRADE from recognized custom M300Boot](firmware/v1.6.1/M300Boot_v1.6.1_SD_UPGRADE.zip)
- [SHA256SUMS](firmware/v1.6.1/SHA256SUMS.txt) · [Manifest](firmware/v1.6.1/RELEASE_MANIFEST.json)
- [English field-test procedure](docs/en/v1.6.1/README.md) · [Polski](docs/pl/v1.6.1/README.md)

The 1.6 ST-LINK planner already used the correct boundary and is unchanged. For the existing RDP0-only ST-LINK and independent diagnostic 0.5.5 files, see [1.6 release notes](RELEASE_NOTES_v1.6.md). Do not remove RDP. Existing M300Boot 1.6 installations need no BOOT update for this installer-only fix. The 1.6 host package and its command `INSTALL V16` remain valid; the SD verifier for the new cards is `tools/verify_sd_v161.py`.

For OEM v2/HW04, use the separate [experimental read-only UART audit kit](diagnostics/HW04_OEM_V2/README.md) only after confirming its prerequisites. Do not use the 1.6.1 SD installer on OEM v2.
