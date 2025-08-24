from flask import Blueprint, request, render_template, redirect, url_for, session, flash
from config import get_db_connection
import datetime

transaction_bp = Blueprint("transaction", __name__, url_prefix="/transaction")

@transaction_bp.route("/deposit", methods=["POST"])
def deposit():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    try:
        amount = float(request.form["amount"])
    except Exception:
        flash("Please enter a valid amount.", "danger")
        return redirect(url_for("home"))

    if amount <= 0:
        flash("Amount must be greater than zero.", "danger")
        return redirect(url_for("home"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("UPDATE users SET balance = balance + %s WHERE id=%s", (amount, session["user_id"]))
    cursor.execute(
        "INSERT INTO transactions (user_id, type, amount, date) VALUES (%s, %s, %s, %s)",
        (session["user_id"], "Deposit", amount, datetime.datetime.now())
    )
    conn.commit()
    conn.close()
    flash("Deposit successful.", "success")
    return redirect(url_for("home"))

@transaction_bp.route("/withdraw", methods=["POST"])
def withdraw():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    try:
        amount = float(request.form["amount"])
    except Exception:
        flash("Please enter a valid amount.", "danger")
        return redirect(url_for("home"))

    if amount <= 0:
        flash("Amount must be greater than zero.", "danger")
        return redirect(url_for("home"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT balance FROM users WHERE id=%s", (session["user_id"],))
    balance = cursor.fetchone()["balance"]

    if balance >= amount:
        cursor.execute("UPDATE users SET balance = balance - %s WHERE id=%s", (amount, session["user_id"]))
        cursor.execute(
            "INSERT INTO transactions (user_id, type, amount, date) VALUES (%s, %s, %s, %s)",
            (session["user_id"], "Withdraw", amount, datetime.datetime.now())
        )
        conn.commit()
        flash("Withdrawal successful.", "success")
    else:
        flash("Insufficient balance.", "danger")
    conn.close()
    return redirect(url_for("home"))

@transaction_bp.route("/history")
def history():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT type, amount, date FROM transactions WHERE user_id=%s ORDER BY date DESC",
        (session["user_id"],)
    )
    transactions = cursor.fetchall()

    cursor.execute("SELECT balance FROM users WHERE id=%s", (session["user_id"],))
    balance = cursor.fetchone()["balance"]
    conn.close()
    return render_template("history.html", transactions=transactions, balance=balance)
