import re 
from datetime import date
from decimal import Decimal, InvalidOperation

if __package__:
    from . import db
else:
    import db
KEYWORDS = {
    "Food" : ["lunch", "dinner", "breakfast", "coffee", "swiggy", "zomato", "restaurant"],
    "Groceries" : ["grocery", "groceries", "milk", "vegetables", "bigbasket"],
    "Transport" : ["uber", "ola", "metro", "bus", "petrol", "fuel", "train"],
    "Bills" : ["rent", "electricity", "internet", "wifi", "recharge", "water"],
    "Entertainment" : ["movie", "netflix", "spotify", "concert", "game"],
    "Health" : ["doctor", "medicine", "hospital", "pharmacy", "clinic"],
}

def categorize(description):
    """pick a category by matching whole words ; falls back to other"""
    words = set(re.findall(r"[a-z]+", description.lower()))
    for category, keywords in KEYWORDS.items():
        if words & set(keywords):
            return category.lower()
    return "other"

def to_paise(text):

    try:
        value = Decimal(str(text).strip())
    except InvalidOperation:
        raise ValueError(f"Invalid amount: {text!r}")
    if not value.is_finite() or value <= 0 or value > Decimal("1000000000"):
        raise ValueError(f"Invalid amount: {text!r}")
    if value != value.quantize(Decimal("0.01")):
        raise ValueError(f"Invalid amount: {text!r}")
    return int(value * 100)

def check_month(month):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise ValueError(f"Invalid month: {month!r}")
    return month

def record(path, amount, description, category = None, spent_on = None):
    paise = to_paise(amount)
    day = date.fromisoformat(spent_on) if spent_on else date.today()
    description = description.strip()
    category = (category or "").strip().title() or categorize(description).title()
    with db.connect(path) as conn:
        new_id = db.add_expense(conn, day.isoformat(), paise, category, description)
    return {"id": new_id, "spent_on": day.isoformat(), "amount": paise /100, "category": category, "description": description}