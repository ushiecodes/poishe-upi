/**
 * arduino/rfid_scanner.ino
 * Poishe UPI — Arduino Nano RFID Reader
 *
 * Hardware:
 *   - Arduino Nano
 *   - MFRC522 RFID module (SPI)
 *       SDA  → D10
 *       SCK  → D13
 *       MOSI → D11
 *       MISO → D12
 *       RST  → D9
 *       3.3V / GND
 *
 * Library: MFRC522 by GithubCommunity (install via Library Manager)
 *
 * Behaviour:
 *   - Waits for Python host to send 'SCAN\n' command over Serial.
 *   - Reads RFID tag UID and sends it formatted as 'XX XX XX XX\n'.
 *   - Sends 'READY\n' on startup so Python knows the device is alive.
 */

#include <SPI.h>
#include <MFRC522.h>

#define RST_PIN   9
#define SS_PIN    10
#define BAUD_RATE 9600

MFRC522 rfid(SS_PIN, RST_PIN);

bool waitingForScan = false;

void setup() {
    Serial.begin(BAUD_RATE);
    SPI.begin();
    rfid.PCD_Init();
    Serial.println("READY");
}

void loop() {
    // Listen for host command
    if (Serial.available()) {
        String cmd = Serial.readStringUntil('\n');
        cmd.trim();
        if (cmd == "SCAN") {
            waitingForScan = true;
            Serial.println("SCANNING");
        } else if (cmd == "STOP") {
            waitingForScan = false;
            Serial.println("IDLE");
        }
    }

    if (!waitingForScan) return;

    // Wait for a card
    if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial()) {
        return;
    }

    // Format UID as "XX XX XX XX"
    String uid = "";
    for (byte i = 0; i < rfid.uid.size; i++) {
        if (i > 0) uid += " ";
        if (rfid.uid.uidByte[i] < 0x10) uid += "0";
        uid += String(rfid.uid.uidByte[i], HEX);
    }
    uid.toUpperCase();

    Serial.println(uid);     // Python reads this line
    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();

    // One scan per SCAN command — go idle until next command
    waitingForScan = false;
}
