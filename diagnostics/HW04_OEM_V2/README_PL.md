# HW04 / OEM v2 UART Audit 0.1.0
[Pełna instrukcja po angielsku](README.md)

**Eksperymentalna aplikacja diagnostyczna, nie bootloader M300Boot i nie Klipper.** Tylko klasyczny M300 HW04 (śruba kulowa), PCB 5.3, płyta M200 przekonwertowana na M300 z bootloaderem OEM v2 akceptującym kod T. Do pierwszej próby konieczne potwierdzenie oznaczenia STM32F103, przewodów UART i dotychczas działającego powrotu do stock.

Pakiet zawiera dedykowany Update.bin (T, 9.9.5), minimalną aplikację UART, skrypt przygotowania dwóch kart, skrypt pełnego odczytu i kontrolę sum. Aplikacja nie ma procedur zapisu Flash, kasowania, Option Bytes, sterowania grzałkami, napędami ani wyświetlaczem. Sama aktualizacja OEM zastępuje jednak APP, więc zrzut jest po aktualizacji diagnostyką, a nie pierwotnym stock. Nie usuwaj RDP.

1. Zabezpiecz działającą kopię OEM i kalibrację. Zrób zdjęcia PCB, MCU i ekranów start/informacje. Przerwij, jeśli nie możesz potwierdzić zgodności MCU i elektrycznej pinów. Drukarka ma być zimna, bezczynna i pod nadzorem.
2. Sklonuj repozytorium i przygotuj dwie osobne karty FAT32:
   ```sh
   git clone https://github.com/MarcinKowalik-AGH/Zortrax-m300-Boot-Loader.git ~/m300boot-audit
   cd ~/m300boot-audit/diagnostics/HW04_OEM_V2
   sha256sum -c SHA256SUMS.txt
   python3 prepare_cards.py --recovery "/sciezka/stock-1.3.1-patchedT-working.Update.bin" --out "$HOME/hw04-cards"
   (cd "$HOME/hw04-cards" && sha256sum -c SHA256SUMS.txt)
   ```
   Oczekuj PASS_HW04_CARDS_STAGED. Skrypt wymaga dokładnego znanego pliku powrotu do OEM; nie tworzy i nie modyfikuje firmware producenta. Skopiuj po jednym Update.bin z katalogów 01 i 02 na dwie osobne opisane karty.
3. Przygotuj Python venv i pyserial oraz zwolnij UART7 od usług (dokładne polecenia w instrukcji EN). UART 3,3 V, PA9 TX → RX hosta, PA10 RX ← TX hosta, wspólne GND; bez podłączania zasilania z adaptera, BOOT0, NRST i SWD.
4. Uruchom diagnostykę z karty 01 przez OEM v2 w normalnym trybie. Po zakończonej aktualizacji wyłącz drukarkę, wyjmij kartę, uruchom bez karty. Ekran OEM v2 może pozostać bez zmian, ponieważ program nie używa OLED. Sprawdź najpierw pasywny banner i dopiero potem wykonaj kopie:
   ```sh
   ~/hw04-audit-venv/bin/python collect.py --port /dev/ttyS7 --out "$HOME/hw04-probe-01" --probe-only --wait-seconds 90
   ~/hw04-audit-venv/bin/python collect.py --port /dev/ttyS7 --out "$HOME/hw04-full-01" --wait-seconds 90
   ```
   Drugie polecenie wykonaj tylko po PASS_HW04_DIAGNOSTIC_BANNER. Oczekuj PASS_HW04_FULL_AUDIT_256K_X2 lub odpowiednika 512K. Przekaż prywatnie ZIP z próby pasywnej i pełnej kopii, również przy niepowodzeniu. W przypadku braku banneru nie powtarzaj aktualizacji z innymi nagłówkami i nie usuwaj RDP.
5. Po zakończeniu aktualizacji i diagnostyki przywróć wcześniej sprawdzony OEM za pomocą osobnej karty 02. Jeżeli powrót nie zadziała, skontaktuj się z autorem i nie kasuj MCU. Nie instaluj M300Boot 1.6/1.6.1 na v2 przed analizą jego bootloadera.

Zweryfikowano offline kompilację i program w emulacji 256/512 KiB, nie na fizycznym OEM v2. Szczegółowe ograniczenia i procedura awaryjna: [README EN](README.md).
