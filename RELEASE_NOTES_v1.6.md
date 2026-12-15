# M300Boot 1.6 — release candidate, 2026-12-15

**Offline-tested candidate; not yet physically qualified.** Previous 1.5 release remains available unchanged.

## Changes

- No compiled reference-unit UID, option-byte or factory-page digest in the SD intermediary. Capture the current unit's UID, options and factory-page hash at preparation; recheck throughout the same powered transaction. Known OEM launcher, exact source BOOT hash, F103/256 KiB and runtime environment checks remain mandatory.
- Accept well-formed factory ID1 and ID3 records with E4 (HW04) or E5 (HW05) in the intermediary and permanent BOOT. Unknown/rejected hardware is not authorized. Hardware ID is still read from the factory record; no factory data is modified. The startup banner no longer claims HW05 on all units.
- HW05 + matching OEM v3 on another unit is the principal candidate for field verification. HW04 is an experimental eligibility profile, not hardware qualification. **OEM v2 and converted M200 boards remain unqualified; do not flash this package merely by editing the model code.**
- Existing two independently verified backup copies, physical release/click/release/5-second hold, whole-session verification, live recovery, fixed page whitelist and APP verification retained.
- First 4 KiB (0x08000000–0x08000FFF) remain untouched. Internal MCU reads of the complete 256 KiB are required; if the prefix cannot be read and verified, stop. A backup obtained through external SWD may be restricted by RDP; never remove protection to continue.
- New host tools: `tools/verify_sd_v16.py`, `tools/check_backup_profile_v16.py`, `tools/stlink_preflight_v16.py`, `tools/v1.6/` (matching UART console/M3B). Older tools remain version-specific.
- OEM restore payload stays 1.3.1; independent diagnostic package stays 0.5.5. No Klipper MCU or host changes.

## Downloads (candidate)

- [FACTORY OEM v3](firmware/v1.6/M300Boot_v1.6_SD_FACTORY_OEMV3.zip)
- [UPGRADE from known M300Boot](firmware/v1.6/M300Boot_v1.6_SD_UPGRADE.zip)
- [ST-LINK offline preflight](firmware/v1.6/M300Boot_v1.6_STLINK.zip) — existing RDP0 only; separately reviewed hardware.
- [Independent diagnostic 0.5.5](firmware/v1.6/M300_BACKUP_0.5.5_UART.zip)
- [SHA256SUMS](firmware/v1.6/SHA256SUMS.txt) · [Manifest](firmware/v1.6/RELEASE_MANIFEST.json)

## Field-test protocol

Use the original M300 Classic board and known source; confirm exact hardware and archive existing diagnostic/working stock. Only then follow the matching [English candidate guide](docs/en/v1.6/README.md) or [Polish guide](docs/pl/v1.6/README.md). If any check fails, stop before a write; send private logs. No new board is claimed physically tested.

## Offline evidence

- Board/installer native C model: 982 passed, including multiple independent UID/factory profiles, E4/E5, all 256 revision-byte values, source tamper, session guard changes, SD pairs and interrupted writes/recovery.
- BOOT regressions: 2155 passed, 34 skipped (hardware/optional paths not run).
- Public package/synthetic-host regression includes same-unit A/B and ST-LINK readback checks. Build uses Debian Clang 19.1.7, linker region and fixed hook checks. Firmware rebuilt from retained 1.4.1 production source with the documented 1.5 release-only changes carried forward (including the 1.5 source hash allowlist). Hardware test: **not performed**.
