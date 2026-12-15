# SD installer 1.6.1 — first field verification
[Polski](../../pl/v1.6.1/README.md) · [Downloads and scope](../../../RELEASE_NOTES_v1.6.1.md)

Permanent BOOT is unchanged at 1.6. The SD installer fixes an incorrect reserved-area boundary. Fully verified independent pre-update backup and a physically reviewed classic HW05 / known OEM v3 / STM32F103 256 KiB are required. No OEM v2 support. Do not remove RDP, erase the chip, or alter the OEM launcher.

1. Preserve the existing backups, the working application and separate stock recovery files offline. Factory Update.bin replaces APP before any BOOT installation; a new installer backup is not a pristine stock backup.
2. With the printer idle, cold and not moving, stop the Klipper host service. Prepare a fresh FAT32 card with exactly the six files from the correct 1.6.1 archive. On the host, verify the extracted files:
   ```sh
   python3 tools/verify_sd_v161.py --card /path/to/card --route factory
   ```
   Use `--route upgrade` only if a recognized custom BOOT is already present.
3. After the OEM update completes and the installer is running (screen: SD installer 1.6.1), reinsert the same card as described in the [1.6 guide](../v1.6/README.md). Select **Check board + SD**. Require `CHECK_SOURCE_CARD_RESTORE_OK`.
4. Select **Backup Flash x2**. Require `PASS_SD_FULL_FLASH_X2`. Stop before **Install / upgrade boot** until the maintainer has reviewed the new backup pair. Copy the completed four files to a private location and check:
   ```sh
   python3 tools/verify_sd_v161.py --backups /private/completed-backups
   ```
   Keep independent original backups separately. If a check fails, report it; do not bypass the guard.
5. After physical review and approval, return to the installer with the same card and create a fresh valid paired backup within the live session if it was restarted. For the separate physical install confirmation and recovery precautions see the [1.6 guide](../v1.6/README.md). After success, permanent BOOT should show 1.6 (not 1.6.1). Reinstall and verify the corresponding stock or Klipper APP; an installer left in APP is not a usable printer. Keep UART at 250000 for initial communication, then deliberately switch both endpoints to the same supported baud.

If a write has already been attempted and the display instructs KEEP POWER, preserve the current powered session and card, contact the maintainer, and do not assume power-loss-safe rollback. No physical test on this new printer has been performed.
