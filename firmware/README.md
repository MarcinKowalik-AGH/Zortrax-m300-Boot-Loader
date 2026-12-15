# M300Boot 1.5 — downloads

> [M300Boot 1.6 candidate downloads](../RELEASE_NOTES_v1.6.md) (offline tested; not hardware qualified).


[English](README.md) · [Polski](README_PL.md)

| Route | Package |
|---|---|
| UPGRADE | [M300Boot_v1.5_SD_UPGRADE.zip](https://github.com/MarcinKowalik-AGH/Zortrax-m300-Boot-Loader/releases/download/v1.5/M300Boot_v1.5_SD_UPGRADE.zip) |
| FACTORY OEMv3 | [M300Boot_v1.5_SD_FACTORY_OEMV3.zip](https://github.com/MarcinKowalik-AGH/Zortrax-m300-Boot-Loader/releases/download/v1.5/M300Boot_v1.5_SD_FACTORY_OEMV3.zip) |
| ST-Link | [M300Boot_v1.5_STLINK.zip](https://github.com/MarcinKowalik-AGH/Zortrax-m300-Boot-Loader/releases/download/v1.5/M300Boot_v1.5_STLINK.zip) |

[SHA-256](v1.5/SHA256SUMS.txt) · [Manifest](v1.5/RELEASE_MANIFEST.json) · [Installation](../docs/en/v1.5/installation.md) · [Validation](../docs/en/v1.5/validation.md).

SD archives have six flat files and temporarily replace APP with installer 1.5; explicitly restore stock or Klipper afterwards. ST-Link contains two addressed segments and preserves APP. The owner reports about two weeks of baseline 1.4 use; the 1.5 build retains the 1.4.1 fixes, has separate offline validation and awaits its own hardware acceptance. [Testing status](../docs/reports/v1.5/HARDWARE_STATUS.json).

The [original Zortrax Bootloader v3](original/README.md) is also available separately: unmodified 32-KiB raw BOOT with provenance and SHA-256.

Unchanged archives: [1.4.1](v1.4.1), [1.4](v1.4), [1.3.1](v1.3.1), [1.1](v1.1). [0.5.5 diagnostic](v1.3.1/M300_BACKUP_0.5.5_UART.zip).
