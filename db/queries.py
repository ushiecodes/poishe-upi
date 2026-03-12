"""
db/queries.py
All raw SQL operations — users, accounts, transactions.
"""

from __future__ import annotations
from decimal import Decimal
from db.connection import get_connection


# ─── Users ────────────────────────────────────────────────────────────────────

def fetch_user(upi_id: str) -> dict | None:
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE upi_id = %s", (upi_id,))
        return cur.fetchone()
    finally:
        conn.close()


def insert_user(upi_id: str, full_name: str, phone: str, hashed_pin: str) -> int:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (upi_id, full_name, phone, upi_pin) VALUES (%s, %s, %s, %s)",
            (upi_id, full_name, phone, hashed_pin)
        )
        conn.commit()
        user_id = cur.lastrowid
        # Create linked bank account with 0 balance
        cur.execute("INSERT INTO bank_accounts (user_id, balance) VALUES (%s, 0.00)", (user_id,))
        conn.commit()
        return user_id
    finally:
        conn.close()


def update_user(upi_id: str, full_name: str | None, phone: str | None, hashed_pin: str | None) -> bool:
    conn = get_connection()
    try:
        cur = conn.cursor()
        fields, values = [], []
        if full_name:
            fields.append("full_name = %s"); values.append(full_name)
        if phone:
            fields.append("phone = %s"); values.append(phone)
        if hashed_pin:
            fields.append("upi_pin = %s"); values.append(hashed_pin)
        if not fields:
            return False
        values.append(upi_id)
        cur.execute(f"UPDATE users SET {', '.join(fields)} WHERE upi_id = %s", values)
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_user(upi_id: str) -> bool:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM users WHERE upi_id = %s", (upi_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def list_all_users() -> list[dict]:
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT u.upi_id, u.full_name, u.phone, b.balance, u.created_at "
            "FROM users u JOIN bank_accounts b ON u.id = b.user_id ORDER BY u.created_at DESC"
        )
        return cur.fetchall()
    finally:
        conn.close()


# ─── Bank Accounts ─────────────────────────────────────────────────────────────

def fetch_balance(upi_id: str) -> Decimal | None:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT b.balance FROM bank_accounts b "
            "JOIN users u ON b.user_id = u.id WHERE u.upi_id = %s",
            (upi_id,)
        )
        row = cur.fetchone()
        return row[0] if row else None
    finally:
        conn.close()


def top_up_balance(upi_id: str, amount: Decimal) -> bool:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE bank_accounts b JOIN users u ON b.user_id = u.id "
            "SET b.balance = b.balance + %s WHERE u.upi_id = %s",
            (amount, upi_id)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


# ─── Transactions ──────────────────────────────────────────────────────────────

def execute_transfer(sender_upi: str, receiver_upi: str, amount: Decimal) -> dict:
    """
    Atomic transfer: debit sender, credit receiver, log transaction.
    Returns dict with status and message.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        conn.start_transaction()

        # Lock rows for update
        cur.execute(
            "SELECT b.balance FROM bank_accounts b "
            "JOIN users u ON b.user_id = u.id WHERE u.upi_id = %s FOR UPDATE",
            (sender_upi,)
        )
        row = cur.fetchone()
        if row is None:
            conn.rollback()
            return {"status": "FAILED", "msg": "Sender account not found."}

        sender_balance: Decimal = row[0]
        if sender_balance < amount:
            conn.rollback()
            # Log failed attempt
            cur2 = conn.cursor()
            cur2.execute(
                "INSERT INTO transactions (sender_upi, receiver_upi, amount, status) VALUES (%s,%s,%s,'FAILED')",
                (sender_upi, receiver_upi, amount)
            )
            conn.commit()
            return {"status": "FAILED", "msg": f"Insufficient funds. Available: ₹{sender_balance:.2f}"}

        # Debit sender
        cur.execute(
            "UPDATE bank_accounts b JOIN users u ON b.user_id = u.id "
            "SET b.balance = b.balance - %s WHERE u.upi_id = %s",
            (amount, sender_upi)
        )
        # Credit receiver
        cur.execute(
            "UPDATE bank_accounts b JOIN users u ON b.user_id = u.id "
            "SET b.balance = b.balance + %s WHERE u.upi_id = %s",
            (amount, receiver_upi)
        )
        # Log transaction
        cur.execute(
            "INSERT INTO transactions (sender_upi, receiver_upi, amount, status) VALUES (%s,%s,%s,'SUCCESS')",
            (sender_upi, receiver_upi, amount)
        )
        conn.commit()

        new_sender_bal = sender_balance - amount
        return {
            "status": "SUCCESS",
            "sender_upi": sender_upi,
            "receiver_upi": receiver_upi,
            "amount": amount,
            "sender_balance_after": new_sender_bal,
        }
    except Exception as e:
        conn.rollback()
        return {"status": "FAILED", "msg": str(e)}
    finally:
        conn.close()
