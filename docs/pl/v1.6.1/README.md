# Instalator SD 1.6.1 — pierwsza weryfikacja sprzętowa
[English](../../en/v1.6.1/README.md) · [Pakiety i zakres](../../../RELEASE_NOTES_v1.6.1.md)

Stały BOOT pozostaje identyczny z wersją 1.6. Poprawiono granicę rezerwy OEM w instalatorze. Wymagana niezależna zweryfikowana kopia i sprawdzona fizycznie klasyczna M300 HW05 / znany OEM v3 / STM32F103 256 KiB. Nie dla OEM v2. Nie usuwaj RDP, nie kasuj MCU i nie zmieniaj launchera.

1. Zachowaj istniejące kopie, działającą aplikację oraz osobne pliki powrotu do OEM. FACTORY zastępuje APP przed instalacją BOOT; kopia z instalatora nie jest pierwotną kopią OEM.
2. Zatrzymaj usługę Klipper na bezczynnej, zimnej drukarce. Przygotuj świeżą kartę FAT32 z sześcioma plikami odpowiedniego ZIP-a 1.6.1. Sprawdź ją poleceniem:
   ```sh
   python3 tools/verify_sd_v161.py --card /sciezka/do/karty --route factory
   ```
   Wariant upgrade wyłącznie dla znanego istniejącego M300Boot.
3. Po zakończeniu aktualizacji OEM i uruchomieniu ekranu SD installer 1.6.1 włóż tę samą kartę według [instrukcji 1.6](../v1.6/README.md). Wybierz **Check board + SD**. Oczekuj `CHECK_SOURCE_CARD_RESTORE_OK`.
4. Wybierz **Backup Flash x2**. Oczekuj `PASS_SD_FULL_FLASH_X2`. Przerwij przed **Install / upgrade boot** do czasu sprawdzenia pary kopii przez autora. Cztery zapisane pliki zachowaj prywatnie i zweryfikuj:
   ```sh
   python3 tools/verify_sd_v161.py --backups /prywatny/katalog-kopii
   ```
   Nie nadpisuj pierwotnych kopii i nie omijaj kontroli.
5. Po akceptacji sprzętu przez autora wróć do instalatora z tą samą kartą; po restarcie utwórz nową parę kopii w sesji. Zastosuj odrębne fizyczne potwierdzenie oraz środki ostrożności z [instrukcji 1.6](../v1.6/README.md). Po sukcesie stały BOOT ma wyświetlać 1.6. Następnie osobno zainstaluj i zweryfikuj docelową APP OEM lub Klipper. Na początku pozostaw 250000 baud; później zmień na zgodną wartość po obu stronach.

Po próbie zapisu i komunikacie KEEP POWER nie wyłączaj ani nie resetuj drukarki, zachowaj kartę oraz skontaktuj się z autorem. Brak sprzętowego testu na nowym egzemplarzu.
