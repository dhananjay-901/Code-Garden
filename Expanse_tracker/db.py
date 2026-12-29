import sqlite3
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id          INTEGER     PRIMARY KEY AUTOINCREMENT,
    spent_on    TEXT        NOT NULL,  -- YYYY-MM-DD
    amount      INTEGER     NOT NULL CHECK (amount >= 0), --paise, never float
    category    TEXT        NOT NULL,
    description TEXT        NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_expenses_spent_on ON expenses(spent_on);
"""

@contextmanager
def connect(path):
    """open the database, commit on success, roll back on error, always close"""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row #access columns by name
    try: 
        conn.executescript(SCHEMA) #ensure schema exists
        with conn:
            yield conn
    finally:
        conn.close()

def add_expense(conn, spent_on, amount, category, description):
    """add a new expense to the database"""
    curr = conn.execute(
        "INSERT INTO expenses (spent_on, amount, category, description) "
        "VALUES (?, ?, ?, ?)",
        (spent_on, amount, category, description),
    )
    return curr.lastrowid

def list_expenses(conn, month=None):
    sql, args = "SELECT * FROM expenses", ()
    if month:
        sql+= " WHERE substr(spent_on, 1, 7) = ?"
        args = (month,)
    sql += " ORDER BY spent_on DESC, id DESC"
    return [dict(row) for row in conn.execute(sql, args)]

def delete_expense(conn, expense_id):
    cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    return cur.rowcount == 1

'''explanation for viewers - never build sql with f strings from user input the ? placeholders send values seperately from the command.
with conn does not close the connection - it only commits or rolls back which is why finally conn.close is there'''