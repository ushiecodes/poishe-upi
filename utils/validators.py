"""
utils/validators.py
Input validation for UPI IDs, amounts, PINs.
"""

import re

# UPI ID format: 2 hex chars, space, 2 hex, space, 2 hex, space, 2 hex
# e.g.  'AB 82 1D 13'
_UPI_PATTERN = re.compile(r'^[0-9A-Fa-f]{2} [0-9A-Fa-f]{2} [0-9A-Fa-f]{2} [0-9A-Fa-f]{2}$')


def is_valid_upi_id(value: str) -> bool:
    return bool(_UPI_PATTERN.match(value.strip()))


def is_valid_amount(value: str) -> tuple[bool, float]:
    try:
        amt = float(value)
        if amt <= 0:
            return False, 0.0
        return True, round(amt, 2)
    except ValueError:
        return False, 0.0


def is_valid_pin(value: str) -> bool:
    """PIN must be 4–6 digits."""
    return value.isdigit() and 4 <= len(value) <= 6
