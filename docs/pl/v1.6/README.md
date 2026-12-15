# M300Boot 1.6 — instrukcja kandydata
[English](../../en/v1.6/README.md) · [Polski](README.md) · [Informacja o wydaniu](../../../RELEASE_NOTES_v1.6.md)

## Przed rozpoczęciem
Wersja 1.6 ma usuniętą blokadę opartą na UID egzemplarza referencyjnego i odczytuje E4/E5. Obsługiwany jest wyłącznie znany OEM v3 lub rozpoznany M300Boot, STM32F103 256 KiB i zgodne rekordy. HW04 wymaga testów sprzętowych. OEM v2 i konwersje M200 nie są zakwalifikowane; nie zmieniaj bajtu modelu na T. Nie przeprowadzono fizycznego testu tego wydania. Nie modyfikuj RDP, Option Bytes ani launchera. Gdy nie można odczytać wewnętrznie pierwszych 4 KiB i potwierdzić ich zgodności, przerwij.

Zachowaj dotychczasowe kopie i działający plik OEM. Sprawdź raport diagnostyczny 0.5.5 poleceniem:
```sh
python3 tools/check_backup_profile_v16.py /private/backup
```
Nie powtarzaj aktualizacji diagnostycznej, jeśli masz już pełne odczyty. Prawidłowy wynik offline jest warunkiem koniecznym, nie gwarancją sprzętowej zgodności.

## Instalacja SD
Pobierz odpowiedni pakiet z [informacji o wydaniu](../../../RELEASE_NOTES_v1.6.md), sprawdź SHA256SUMS, skopiuj dokładnie sześć plików do głównego katalogu świeżej karty FAT32. Weryfikuj wyłącznie narzędziem 1.6:
```sh
python3 tools/verify_sd_v16.py --card /media/you/M300_CARD --route factory
# Dla rozpoznanego istniejącego M300Boot: --route upgrade
```
FACTORY: oryginalny OEM przyjmie Update.bin, poczekaj na ukończenie. Wyłącz, wyjmij kartę, uruchom SD installer 1.6, włóż tę samą kartę. UPGRADE: obecny M300Boot sprawdza i instaluje plik M300APP.M3B zawierający instalator; sprawdź pamięć i uruchom aplikację instalatora.

1. Check board + SD — wymagany CHECK_SOURCE_CARD_RESTORE_OK.
2. Po zwolnieniu i nowym kliknięciu: Backup Flash x2 — wymagany PASS_SD_FULL_FLASH_X2. Puste szablony to nie kopie.
3. W tej samej sesji: Install / upgrade boot; zwolnij, kliknij, zwolnij, następnie przytrzymaj nieprzerwanie 5 s; obrót anuluje. Poczekaj na INSTALL_OK_STAGE2_AND_ASSETS_VERIFIED lub informację o identycznym celu bez zapisów.
4. Restart to boot; przerwij odliczanie pokrętłem. Sprawdź wersję 1.6. Po stabilnym wyniku wyłącz, zachowaj cztery uzupełnione pliki backupu, zweryfikuj:
```sh
python3 tools/verify_sd_v16.py --backups /private/completed-backups
```
Nie nadpisuj kopii szablonami. Kopia powstaje po instalacji pośrednika, przed wymianą BOOT. W razie błędu KEEP POWER po rozpoczęciu zapisu zachowaj zasilanie i tę samą kartę; przekaż kod błędu i log, nie resetuj. Odzyskanie w żywej sesji wymaga tych samych prawidłowych dwóch kopii i potwierdzenia.

Po instalacji BOOT nadal działa pośrednik w APP. Zainstaluj sprawdzone RESTORE.BIN (OEM 1.3.1) lub właściwe M300APP.M3B z [portu Klippera](https://github.com/MarcinKowalik-AGH/Zortrax-m300-Klipper/tree/orange-pi). Wybierz, sprawdź, zainstaluj po świeżym przytrzymaniu 2 s, zweryfikuj Flash. Ustaw zgodny UART i uruchom aplikację osobnym potwierdzeniem 2 s. Konsola i ibtool dla 1.6 są w tools/v1.6. Polecenie instalatora: INSTALL V16. Szczegóły gestów i odzyskania w [ilustrowanej instrukcji 1.5](../v1.5/installation.md); używaj plików i narzędzi 1.6. ST-LINK tylko po odrębnej kwalifikacji, gdy RDP jest już wyłączone.
