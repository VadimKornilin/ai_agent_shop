import re
import sqlite3
from pathlib import Path

TODAY = "2026-12-15"
ROOT = Path(__file__).resolve().parents[1] / "shop"


def connect(path=":memory:"):
    db = sqlite3.connect(path, check_same_thread=False)
    db.row_factory = sqlite3.Row
    if not db.execute("SELECT 1 FROM sqlite_master WHERE name='orders'").fetchone():
        db.executescript((ROOT / "shop.sql").read_text(encoding="utf8"))
    db.execute("PRAGMA foreign_keys=ON")
    return db


def orders(db, email, number=None, baseline=False):
    if not email:
        return []
    columns = ", o.comment" if baseline else ""
    rows = db.execute(f"""
        SELECT o.id, c.title, o.status, o.amount, o.created_at, o.progress_pct,
               c.start_date, r.created_at AS refunded, s.created_at AS certificate
               {columns}
        FROM orders o JOIN customers u ON u.id=o.customer_id
        JOIN courses c ON c.id=o.course_id
        LEFT JOIN refunds r ON r.order_id=o.id
        LEFT JOIN certificates s ON s.order_id=o.id
        WHERE u.email=? AND (? IS NULL OR o.id=?) ORDER BY o.id
    """, (email, number, number))
    return [dict(row) for row in rows]


def check(order, action):
    if action == "certificate" and order["certificate"]:
        return "Сертификат уже выдан " + order["certificate"]
    if order["refunded"] or order["status"] == "refunded":
        return "Деньги уже возвращены."
    if order["status"] != "paid":
        return "Заказ отменён, оплаты нет."
    if action == "refund":
        if order["start_date"] <= TODAY:
            if order["created_at"] < "2026-12-01" or order["progress_pct"] >= 30:
                return "Возврат невозможен. Нужны оплата с 1 декабря и прогресс меньше 30%."
    elif action == "certificate":
        if order["progress_pct"] < 80:
            return "Для сертификата нужно пройти минимум 80%."
    else:
        raise ValueError("Неизвестная операция")


def confirm(db, email, pending):
    action, owner, snapshot = pending
    number = snapshot["id"]
    with db:
        db.execute("BEGIN IMMEDIATE")
        rows = orders(db, email, number)
        if owner != email or rows != [snapshot] or check(rows[0], action):
            return "Данные изменились. Запросите операцию заново."
        if action == "refund":
            db.execute("INSERT INTO refunds(order_id,amount,created_at,reason) VALUES(?,?,?,?)",
                       (number, snapshot["amount"], TODAY, "По запросу покупателя"))
            db.execute("UPDATE orders SET status='refunded' WHERE id=?", (number,))
            return f"Возврат {snapshot['amount']} ₽ по {number} оформлен. Зачисление за 5–10 рабочих дней."
        db.execute("INSERT INTO certificates(order_id,created_at) VALUES(?,?)", (number, TODAY))
        return f"Сертификат по {number} выдан {TODAY}."


def search(query):
    words = {w[:5] for w in re.findall(r"\w+", query.lower()) if len(w) >= 3}
    if words & {"зачис", "денег", "деньг", "верну"}:
        words.add("возвр")
    hits = []
    for file in ("rules.md", "courses.md"):
        for section in (ROOT / file).read_text(encoding="utf8").split("\n## ")[1:]:
            title = section.splitlines()[0].lower()
            score = sum(4*(w in title) + (w in section.lower()) for w in words)
            if score:
                hits.append((score, file + " — " + section.strip()))
    return [s for _, s in sorted(hits, reverse=True)[:3]]
