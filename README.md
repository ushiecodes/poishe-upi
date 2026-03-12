# Poishe UPI — CLI Mock UPI Application

A terminal-based UPI payment simulator with RFID tag support via Arduino Nano and MySQL.  
Built with Python 3.12, runs entirely on the CLI.

**Authors:** Utkarsh Kamat and Mayank Gaonkar 
**Version:** 1.0.0  
**GitHub:** https://github.com/ushiecodes/poishe-upi.git

---

## Requirements

| Tool | Version | Notes |
|---|---|---|
| Python | 3.12+ | Managed via `uv` recommended |
| MySQL | 8.0+ | Community Server works fine |
| Arduino Nano | Any | Optional — keyboard fallback available |
| MFRC522 RFID module | Any | Wired to Nano via SPI |

---

## Setup (Windows)

### 1. Clone the repo

```bash
git clone https://github.com/ushiecodes/poishe-upi.git
cd poishe-upi
```

### 2. Install Python dependencies

If using `uv`:
```bash
uv add mysql-connector-python bcrypt pyserial python-dotenv
```

If using `pip`:
```bash
pip install -r requirements.txt
```

### 3. Create your `.env` file

Create a file called `.env` in the project root (same folder as `main.py`):

```
POISHE_DB_HOST=localhost
POISHE_DB_USER=root
POISHE_DB_PASS=yourpassword
POISHE_DB_NAME=poishe_upi
POISHE_SERIAL_PORT=COM7
POISHE_SERIAL_BAUD=9600
```

> **How to find your COM port:**  
> Plug in your Arduino Nano → open Device Manager → expand "Ports (COM & LPT)" → note the COM number (e.g. COM7).  
> Set `POISHE_SERIAL_PORT` to that value.

> **No Arduino?**  
> Leave `POISHE_SERIAL_PORT` as any value. The app will automatically fall back to keyboard input.

### 4. Set up the database

Open MySQL shell:
```bash
mysql -u root -p
```

Once inside, run:
```sql
SOURCE C:/full/path/to/poishe-upi/db/schema.sql
```

Replace the path with your actual project path. Then verify:
```sql
USE poishe_upi;
SHOW TABLES;
```

You should see: `bank_accounts`, `transactions`, `users`.

> **Why not `mysql -u root -p < db/schema.sql`?**  
> On Windows with Git Bash, the `<` redirect can silently fail. Using `SOURCE` inside the MySQL shell is more reliable.

### 5. Flash the Arduino

1. Open Arduino IDE
2. Go to **File → Open** → select `arduino/rfid_scanner.ino`
3. Install the MFRC522 library:  
   **Sketch → Include Library → Manage Libraries** → search `MFRC522` → install **MFRC522 by GithubCommunity**
4. Set board: **Tools → Board → Arduino AVR Boards → Arduino Nano**
5. Set processor: **Tools → Processor → ATmega328P (Old Bootloader)**
6. Set port: **Tools → Port → COM7** (your port may differ)
7. Click **Upload (→)**

> **MFRC522 wiring:**
> | MFRC522 Pin | Arduino Nano Pin |
> |---|---|
> | SDA | D10 |
> | SCK | D13 |
> | MOSI | D11 |
> | MISO | D12 |
> | RST | D9 |
> | 3.3V | 3.3V |
> | GND | GND |

### 6. Run the app

```bash
uv run python main.py
```

Or with pip:
```bash
python main.py
```

---

## First Time Usage

1. Launch the app → you'll see the Poishe UPI banner and Main Menu
2. Go to **2. CRUD Database → 1. Create New User**
3. Scan an RFID tag (or type a UID manually in format `AB 82 1D 13`)
4. Enter name, phone, and a 4–6 digit PIN
5. Go to **4. Add Money to Account** to top up the user's balance
6. Go back to **Main Menu → 1. Initiate UPI Transaction** to send money

---

## UPI ID Format

UPI IDs in this system are raw RFID tag UIDs in hex format:

```
AB 82 1D 13
```

4 pairs of hex characters separated by spaces — exactly what the MFRC522 module reads off the tag. Each physical tag has a unique UID burned into it at the factory.

---

## Troubleshooting

### `Unknown database 'poishe_upi'`
The schema didn't run correctly. Use the `SOURCE` method inside the MySQL shell instead of the `<` redirect. See Step 4 above.

### `.env` values not being picked up
Make sure `python-dotenv` is installed (`uv add python-dotenv`) and that `load_dotenv()` is called at the top of `main.py`. Restart the terminal after editing `.env`.

### `Access is denied` on COM port
Another program (Arduino IDE Serial Monitor, another terminal, etc.) is holding the port open. Close everything that could be using COM7 and try again.

### `not in sync` error when uploading to Arduino
Try changing the processor to **ATmega328P (Old Bootloader)** under **Tools → Processor**. Also make sure the Python app is not running when you upload — it locks the COM port.

### RFID output not recognised (`Unrecognised RFID data`)
Your Arduino has a different sketch flashed. Flash `arduino/rfid_scanner.ino` from this repo — it outputs clean UIDs in `XX XX XX XX` format only.

### Keyboard fallback activates even with Arduino plugged in
- Check `POISHE_SERIAL_PORT` in your `.env` matches the actual COM port
- Make sure `python-dotenv` is installed and `load_dotenv()` is in `main.py`
- Check the Arduino is fully powered (try a different USB cable)

### `ImportError` on any module
You likely have an empty file. Run this to check:
```bash
for f in utils/config.py utils/validators.py utils/rfid_reader.py auth/security.py db/connection.py db/queries.py src/transaction.py src/crud.py; do
  echo "$(wc -l < $f)  $f"
done
```
Any file showing `0` lines needs its content pasted in from the repository.

---

## Project Structure

```
poishe-upi/
├── main.py                  # Entry point — run this
├── requirements.txt         # pip dependencies
├── .env                     # Your local config (never commit this)
├── arduino/
│   └── rfid_scanner.ino     # Arduino sketch — flash this to the Nano
├── auth/
│   └── security.py          # bcrypt PIN hashing and verification
├── db/
│   ├── schema.sql            # MySQL schema — run once to set up DB
│   ├── connection.py         # MySQL connection pool
│   └── queries.py            # All DB operations (users, accounts, transactions)
├── src/
│   ├── menu.py               # Main menu loop
│   ├── transaction.py        # UPI transaction flow
│   └── crud.py               # User management and top-up
└── utils/
    ├── config.py             # Reads env vars, exposes DB_CONFIG
    ├── validators.py         # UPI ID, amount, PIN validation
    ├── display.py            # ANSI colours, banner, CLI helpers
    └── rfid_reader.py        # Serial reader with keyboard fallback
```

---

## Security Notes

- UPI PINs are **bcrypt hashed** before storing — never saved in plain text
- `.env` is in `.gitignore` — your DB password will never be committed
- Transactions use **MySQL row-level locking** (`SELECT ... FOR UPDATE`) to prevent race conditions
- Failed transactions (e.g. insufficient funds) are logged in the `transactions` table with status `FAILED`
