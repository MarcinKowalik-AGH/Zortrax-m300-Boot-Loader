# HW04 / OEM v2 UART audit 0.1.0 — experimental
[Polski](README_PL.md)

**Target:** the original-style M300 Classic HW04 (ballscrew), PCB Rev 5.3 with a converted M200 board and OEM bootloader v2 accepting model code T. This is a standalone diagnostic candidate, NOT M300Boot or Klipper. It is not hardware-qualified. Do not use it to update HW05/v3, Plus, Dual or Inventure.

The diagnostic image is independently compiled for STM32F103, linked at 0x08008000, with OEM-compatible model code T, revision 9.9.5, length, MAC and encrypted envelope. It uses USART1 PA9/PA10 only; it has no OLED, SD, heater, motor, arbitrary-address, erase/program, option-byte or reset commands. The OEM SD update itself **temporarily replaces APP** before diagnostic code runs. Full Flash copies will therefore be POST-UPDATE; they are not pristine stock backups. OEM v2 handoff is not yet demonstrated and recovery cannot be guaranteed.

## 1. Preconditions and two cards
- Confirm printer still runs known working stock 1.3.1 and displays OEM bootloader v2. Photograph the PCB on both sides, MCU marking (STM32F103), connectors, stock Information and boot screen, and preserve the original firmware, calibration/settings, and the known working rollback file separately. If the MCU or wiring differs, stop. Do not use this on an unverified target.
- Keep the printer idle, cold, supervised and stable powered. Have the recovery SD ready before attempting diagnostic. Verify 3.3 V TTL levels, cross TX/RX and common GND, with no adapter power wire, BOOT0, NRST or SWD control in the serial connection. On a powered-off printer, verify pin mapping first; don't assume that a 5.3 label always means identical wiring. No heater/homing/printing during this test.
- **Never remove RDP, erase the chip or change Option Bytes**. On the STM32F1, removing read protection erases main Flash (ST PM0075, section 2.4.2). Do not use STM32 ROM bootloader or OpenOCD write/unlock operations here.
- Use the exact rollback that already restored this particular v2 board, the patched T/1.3.0 outer header wrapping stock M300 1.3.1. The kit deliberately does not redistribute that file. Do not substitute or patch another image.

On the BTT Pi 2/Armbian or a computer used for SD preparation:
```sh
git clone https://github.com/MarcinKowalik-AGH/Zortrax-m300-Boot-Loader.git ~/m300boot-audit
cd ~/m300boot-audit/diagnostics/HW04_OEM_V2
sha256sum -c SHA256SUMS.txt
python3 prepare_cards.py --recovery "/absolute/path/stock-1.3.1-patchedT-working.Update.bin" --out "$HOME/hw04-cards"
(cd "$HOME/hw04-cards" && sha256sum -c SHA256SUMS.txt)
```
If using an existing checkout, fetch the current main branch and enter this directory rather than replacing your existing Klipper checkout. Expect PASS_HW04_CARDS_STAGED. If it fails, do not proceed. No hardware access or formatting is performed by this command.

Use two separate labelled FAT32 SD cards. Copy only 01_DIAGNOSTIC_CARD/Update.bin to diagnostic card root, and only 02_RECOVERY_CARD/Update.bin to recovery card root. Verify each copied file against its staged SHA-256 using your actual mount paths. Safely eject both. Keep all other files and recovery copies off the diagnostic card.

## 2. Prepare UART on the BTT Pi 2
Install Python dependencies (no system Python package changes required; install python3-venv via your system package manager only if missing).
```sh
python3 -m venv ~/hw04-audit-venv
~/hw04-audit-venv/bin/python -m pip install -r requirements.txt
ls -l /dev/ttyS7
cat /proc/cmdline
sudo systemctl stop klipper
sudo systemctl stop serial-getty@ttyS7.service
sudo fuser -v /dev/ttyS7
```
The last command should show no process using the port. If no Klipper or getty service exists, it can be skipped. If the kernel console uses ttyS7, resolve that conflict without launching the diagnostic; do not share the device. UART7 was Nikita's verified **host** device on HW05; separately verify the HW04 PCB pins. MCU PA9 TX → BTT Pi RX, PA10 RX ← BTT Pi TX, GND ↔ GND; 250000 baud 8N1, no flow control. If pinout or logic level is uncertain, stop rather than experimenting.

## 3. Launch the diagnostic via OEM v2
1. Turn off the idle printer. Insert the DIAGNOSTIC card only.
2. Start the printer normally (BOOT0 LOW, no SWD). Allow the OEM update procedure to finish; never cut power while update is in progress.
3. Only after the OEM update has finished, power off, safely remove the diagnostic card and start normally without SD. The Pi may also reboot with the printer. Reconnect SSH; check again that ttyS7 has no competing service.
4. The minimal diagnostic does **not** drive the OLED. The Zortrax bootloader v2 screen may remain even when the UART application is running. Do not use the screen alone to infer success.
5. Probe passively first; the script never sends commands before the exact diagnostic banner.
```sh
cd ~/m300boot-audit/diagnostics/HW04_OEM_V2
~/hw04-audit-venv/bin/python collect.py --port /dev/ttyS7 --out "$HOME/hw04-probe-01" --probe-only --wait-seconds 90
```
Expect PASS_HW04_DIAGNOSTIC_BANNER. If you do not see it, stop. Preserve the probe ZIP and photographs; don't retry with other model/version bytes and don't remove RDP. If the OEM update is no longer in progress, try the previously verified recovery card as described below.

## 4. Collect both complete memory copies
With a successful probe, still no SD card and no other serial client:
```sh
~/hw04-audit-venv/bin/python collect.py --port /dev/ttyS7 --out "$HOME/hw04-full-01" --wait-seconds 90
```
Use a fresh output directory for each run. Allow several minutes; the FLASH_A.bin and FLASH_B.bin sections will report progress. The collector reads MCU identity and capacity; it compares independent pairs of SIZE, UID, OPTIONS, BOOT (32 KiB), DATA (8 KiB at M300's 0x0803E000), physical TOP (last 8 KiB), and complete measured Flash (256 or 512 KiB). It checks offset, frame CRC32, exact length, exact A/B equality, overlapping regions, INFO invariants and the pinned diagnostic application and signed payload hash. Unknown capacity/MCU or any failure stops the sequence. A 512 KiB read is not proof of an M300 memory layout; conventional M300 data locations are retained as evidence, not assumed owned or valid for writing.

Expect PASS_HW04_FULL_AUDIT_256K_X2 or PASS_HW04_FULL_AUDIT_512K_X2. Preserve the entire directory and generated ZIP. The collector also creates the ZIP and failure report when a capture fails after its output directory was created. Verify the archive privately before sending:
```sh
(cd "$HOME/hw04-full-01" && sha256sum -c SHA256SUMS.txt)
```
Send privately **both** hw04-probe-01.zip and hw04-full-01.zip if present (including a failed or partial one), plus the board photos, exact MCU marking, Information/boot screens, whether update finished, and whether rollback worked. Never post UID, OPTIONS, factory page, full Flash, calibration or logs publicly. Both full reads are post-diagnostic update; no claim that pre-update APP was preserved.

## 5. Return to stock
After the OEM update has finished and the collector has closed the serial port, turn off normally. Insert the RECOVERY card, start normally, and allow the previously tested stock update to finish. Power off, remove the card and boot normally. Verify stock 1.3.1 and the recorded printer information; do not perform heating/motion until settings and hardware are correctly verified. If stock does not restore, stop and send the observations; DO NOT unprotect or erase. Do not install M300Boot 1.6/1.6.1 HW05 packages on this v2 board. The maintainer will review BOOT and build the actual v2-compatible installation path separately.

## Development validation (not a physical test)
The exact raw application was rebuilt using Clang 19.1.7 and matched the released application SHA-256. The compiled Cortex-M3 application was exercised in Unicorn with synthetic 256/512 KiB Flash, all fixed ranges and refused writes/arbitrary address requests; no Flash or option writes, and only the explicitly whitelisted CPU/UART/clock/watchdog registers were written. Host unit tests exercised fragmented wire reads, CRC, pair mismatches and recovery hash checks. It is an emulated UART peripheral, not OEM v2, PCB pin mapping, RDP or actual power-loss recovery. Refer to VALIDATION.json.
- This repository includes the verified encrypted diagnostic candidate, public host tools and synthetic host tests. The standalone firmware source, raw build and emulation harness are retained in the maintainer’s private project archive, consistent with the existing publication policy. No vendor keys or private data are bundled.
- Primary documentation: [ST PM0075](https://www.st.com/resource/en/programming_manual/pm0075-stm32f10xxx-flash-memory-microcontrollers-stmicroelectronics.pdf) and [STM32F10xxx RM0008](https://www.st.com/resource/en/reference_manual/cd00171190.pdf). Neither document establishes Zortrax board compatibility.
