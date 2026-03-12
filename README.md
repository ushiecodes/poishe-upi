# Poishe UPI — CLI Mock UPI Application

A terminal-based UPI payment simulator with RFID tag support via Arduino Nano.

## Requirements

- Python 3.12+
- MySQL 8.0+
- Arduino Nano + MFRC522 RFID module (optional — keyboard fallback available)

## Setup

### 1. Database
```bash
mysql -u root -p < db/schema.sql
```

### 2. Python environment
```bash
pip install -r requirements.txt
```

### 3. Configure environment (optional — defaults to localhost root)
```bash
export POISHE_DB_HOST=localhost
export POISHE_DB_USER=root
export POISHE_DB_PASS=yourpassword
export POISHE_DB_NAME=poishe_upi
export POISHE_SERIAL_PORT=/dev/ttyUSB0   # or COM3 on Windows
export POISHE_SERIAL_BAUD=9600
```

### 4. Flash Arduino
- Open `arduino/rfid_scanner.ino` in Arduino IDE
- Install library: **MFRC522 by GithubCommunity**
- Flash to your Nano
- Note the serial port it appears on and set `POISHE_SERIAL_PORT`

### 5. Run
```bash
python main.py
```
If no Arduino is connected, the app falls back to keyboard input automatically.

## Project Structure

```
poishe_upi/
├── main.py                  # Entry point
├── requirements.txt
├── arduino/
│   └── rfid_scanner.ino     # Arduino sketch (SCAN/STOP protocol)
├── auth/
│   └── security.py          # bcrypt PIN hashing/verification
├── db/
│   ├── schema.sql            # MySQL schema
│   ├── connection.py         # Connection pool
│   └── queries.py            # All DB operations (users, accounts, txns)
├── src/
│   ├── menu.py               # Main menu loop
│   ├── transaction.py        # UPI flow (balance, transfer)
│   └── crud.py               # User management + top-up
└── utils/
    ├── config.py             # DB + serial config
    ├── validators.py         # UPI ID, amount, PIN validation
    ├── display.py            # ANSI colours, banner, helpers
    └── rfid_reader.py        # Serial/keyboard input abstraction
```

## UPI ID Format

Tags are read as raw hex UIDs: `AB 82 1D 13`  
(8 hex chars in 4 pairs separated by spaces — this is the native MFRC522 UID format)

## Notes

- Transactions are atomic — MySQL transactions with row-level locking prevent race conditions.
- PINs are bcrypt-hashed in the database, never stored in plain text.
- Serial communication uses a command protocol: Python sends `SCAN`, Arduino responds with UID, then goes idle until next `SCAN`.
