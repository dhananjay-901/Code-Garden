import os 
from datetime import date
from decimal import Decimal

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field 

from . import analytics, charts, core, db

app = FastAPI(title = "Expense Tracker")
DB_PATH = os.getenv("EXPENSE_DB", "expenses.db")

class ExpenseIn(BaseModel):
    amount: Decimal = Field(gt=0, decimal_places=2, examples = ["249.50"])
    description: str = Field(min_length=1, max_length=200)
    category: str | None = Field(default=None, max_length=40)
    spent_on: date | None = None

def valid_month(month):
    try: 
        return core.check_month(month)
    except ValueError as error: 
        raise HTTPException(422, str(error))

@app.post("/expenses", status_code=201)

def create_expense(item: ExpenseIn):
    day = item.spent_on.isoformat() if item.spent_on else None
    try:
        return core.record(DB_PATH, item.amount, item.description, item.category, day)
    except ValueError as error:
        raise HTTPException(422, str(error))

@app.get("/expenses")
def get_expenses(month: str | None = None):
    if month:
        valid_month(month)

    with db.connect(DB_PATH) as conn:
        rows = db.list_expenses(conn, month)
    return [{**r, "amount": r["amount"] / 100} for r in rows]

@app.delete("/expenses/{expense_id}", status_code = 204)
def remove_expense(expense_id: int):
    with db.connect(DB_PATH) as conn:
        found = db.delete_expense(conn, expense_id)
    if not found:
        raise HTTPException(404, "expense not found")

@app.get("/reports/{month}")
def report(month : str):
    return analytics.summary(DB_PATH, valid_month(month))

@app.get("/charts/categories/{month}")
def categories_png(month : str):
    try:
        png = charts.category_chart(DB_PATH, valid_month(month))

    except LookupError as error:
        raise HTTPException(404, str(error))
    return Response(png, media_type="image/png")

@app.get("/charts/trend")
def trend_png():
    try:
        png = charts.trend_chart(DB_PATH)
    except LookupError as error:
        raise HTTPException(404, str(error))
    return Response(png, media_type="image/png")