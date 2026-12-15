# M300Boot 1.6 candidate — installation
[English](README.md) · [Polski](../../pl/v1.6/README.md) · [Release notes](../../../RELEASE_NOTES_v1.6.md)

## Read this before installing
1. Only a classic M300, the known OEM v3 or an exact known custom M300Boot, and a 256 KiB F103 are candidates. E4/E5 factory records are recognized, but HW04 and converted boards are experimental. Do not use on OEM v2, M200 or unknown wiring. Neither a source hash nor valid factory records establish physical compatibility alone.
2. Preserve your existing two full diagnostic backups and original working stock image. Use the independent [0.5.5 diagnostic](../../../firmware/v1.6/M300_BACKUP_0.5.5_UART.zip) only in its qualified context; if already read successfully, do not reinstall it merely to duplicate the result. Run `python3 tools/check_backup_profile_v16.py /private/backup` offline and send its output privately if qualification is pending. A profile match is necessary, not sufficient to install.
3. No option bytes/RDP changes, mass erase, or replacement of the OEM launcher. The first 4 KiB are preserved and verified; internal read must succeed, as with the full 256 KiB backup. If not, stop.

## FACTORY / UPGRADE
Download the correct archive from the [release notes](../../../RELEASE_NOTES_v1.6.md). Verify the release SHA256SUMS. Unpack exactly the six files in the root of a fresh FAT32 card. Run:
```sh
python3 tools/verify_sd_v16.py --card /media/you/M300_CARD --route factory
# For an already recognized custom boot, use --route upgrade instead.
```
The four A5-filled slots are NOT a backup. FACTORY uses OEM `Update.bin`; let the original update complete, power off/remove the card and start **SD installer 1.6**, then reinsert the same card. UPGRADE uses the intermediary `M300APP.M3B`; check, install, verify and launch it via your existing BOOT.

- **Check board + SD** → `CHECK_SOURCE_CARD_RESTORE_OK`.
- Fresh click after releasing knob; **Backup Flash x2** → `PASS_SD_FULL_FLASH_X2`.
- Fresh click, **Install / upgrade boot** → release, click once, release, fresh continuous 5-second hold; rotation cancels, 45-second timeout. Keep power stable. Require `INSTALL_OK_STAGE2_AND_ASSETS_VERIFIED` (or `ALREADY_TARGET_V16_NO_BOOT_WRITES`).
- Restart to boot, interrupt countdown with the knob. Confirm version 1.6. Once stable, power off, preserve completed four backup files privately, verify with:
```sh
python3 tools/verify_sd_v16.py --backups /private/completed-backups
```

These copies are read after the intermediary replaced APP, before BOOT was replaced. Preserve separate original stock evidence. Do not overwrite them with blank templates. If the screen says KEEP POWER after an attempted write, keep the same powered session and card, preserve the error/log, contact the maintainer; use live recovery only with verified same-session backups and confirmed physical prompt. Do not reset or assume automatic rollback.

SD migration leaves the intermediary in APP. Install and verify the included approved `RESTORE.BIN` to return to original 1.3.1, or install the matching [Klipper MCU app](https://github.com/MarcinKowalik-AGH/Zortrax-m300-Klipper/tree/orange-pi) through the new BOOT. Select the real app (not intermediary); check, install with fresh 2-second hold, verify Flash, set matching UART baud then launch with separate 2-second hold. Use the matching 1.6 host tools under `tools/v1.6/`; installer UART command `INSTALL V16` if used, still requires SD backups and physical confirmation.

Reference [1.5 illustrated installation](../v1.5/installation.md) for identical physical gestures and recovery boundaries; follow 1.6 identities and checksums, not older files or fixed-device verifier. ST-LINK candidate archive has its own offline plan and readback checks, no programmer access or unprotect.
