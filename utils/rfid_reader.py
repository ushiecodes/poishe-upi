"""
utils/rfid_reader.py
Reads a UPI ID from the Arduino Nano via serial using the SCAN/STOP command protocol.
Falls back to keyboard input if the port is unavailable (dev/testing mode).
"""

from __future__ import annotations
import time
from utils.display import info, error, C
from utils.validators import is_valid_upi_id


def read_rfid_input(prompt_label: str = "Scan RFID tag") -> str:
    try:
        import serial
        from utils.config import SERIAL_PORT, SERIAL_BAUD
        return _read_from_serial(SERIAL_PORT, SERIAL_BAUD, prompt_label)
    except ImportError:
        info("[WARN] pyserial not installed — using keyboard fallback.")
        return _read_from_keyboard(prompt_label)
    except Exception as e:
        error(f"Serial unavailable ({e}) — keyboard fallback active.")
        return _read_from_keyboard(prompt_label)


def _read_from_serial(port: str, baud: int, label: str) -> str:
    import serial
    info(f"[RFID] {label} — connecting to {port} @ {baud} baud...")
    with serial.Serial(port, baud, timeout=30) as ser:
        time.sleep(2)
        ser.reset_input_buffer()
        ser.write(b"SCAN\n")
        info("[RFID] Ready — scan your tag now.")
        while True:
            raw = ser.readline().decode("utf-8", errors="ignore").strip()
            if not raw or raw in ("READY", "SCANNING", "IDLE"):
                continue
            print(f"  {C.DIM}[RFID] received: {raw}{C.RESET}")
            upi = raw.upper()
            if is_valid_upi_id(upi):
                return upi
            error(f"Unrecognised RFID data: '{raw}'. Scan again.")
            ser.write(b"SCAN\n")


def _read_from_keyboard(label: str) -> str:
    info(f"[KEYBOARD MODE] {label}")
    while True:
        val = input(
            f"  {C.CYAN}»  {C.RESET}Enter UPI ID (format: AB 82 1D 13) or Q to cancel: "
        ).strip().upper()
        if val == "Q":
            raise KeyboardInterrupt
        if is_valid_upi_id(val):
            return val
        error("Invalid format. Expected: XX XX XX XX  (hex pairs separated by spaces)")
