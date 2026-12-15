# M300Boot 1.5 — pobieranie

> [Pliki kandydata M300Boot 1.6](../docs/pl/v1.6/README.md) (testy offline; bez kwalifikacji sprzętowej).


[English](README.md) · [Polski](README_PL.md)

| Droga | Paczka |
|---|---|
| UPGRADE | [M300Boot_v1.5_SD_UPGRADE.zip](https://github.com/MarcinKowalik-AGH/Zortrax-m300-Boot-Loader/releases/download/v1.5/M300Boot_v1.5_SD_UPGRADE.zip) |
| FACTORY OEMv3 | [M300Boot_v1.5_SD_FACTORY_OEMV3.zip](https://github.com/MarcinKowalik-AGH/Zortrax-m300-Boot-Loader/releases/download/v1.5/M300Boot_v1.5_SD_FACTORY_OEMV3.zip) |
| ST-Link | [M300Boot_v1.5_STLINK.zip](https://github.com/MarcinKowalik-AGH/Zortrax-m300-Boot-Loader/releases/download/v1.5/M300Boot_v1.5_STLINK.zip) |

[SHA-256](v1.5/SHA256SUMS.txt) · [Manifest](v1.5/RELEASE_MANIFEST.json) · [Instalacja](../docs/pl/v1.5/installation.md) · [Walidacja](../docs/pl/v1.5/validation.md).

Archiwa SD zawierają sześć plików i chwilowo zastępują APP instalatorem 1.5; potem jawnie przywróć stock lub Klipper. ST-Link zawiera dwa adresowane segmenty i zachowuje APP. Właściciel zgłosił około dwóch tygodni użytkowania bazy 1.4; kompilacja 1.5 zachowuje poprawki 1.4.1, ma osobną walidację programową i oczekuje osobnego odbioru sprzętowego. [Status testów](../docs/reports/v1.5/HARDWARE_STATUS.json).

Osobno udostępniono [oryginalny Zortrax Bootloader v3](original/README_PL.md): niezmieniony surowy BOOT 32 KiB z opisem pochodzenia i SHA-256.

Niezmienione archiwum: [1.4.1](v1.4.1), [1.4](v1.4), [1.3.1](v1.3.1), [1.1](v1.1). [0.5.5 diagnostic](v1.5/M300_BACKUP_0.5.5_UART.zip).
