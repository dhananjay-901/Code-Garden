from . import db

def by_category(path, month):
    with db.connect(path) as conn:
        rows = conn.execute(
            "SELECT category, SUM(amount) AS total FROM expenses "
            "WHERE substr(spent_on, 1, 7) = ? "
            "GROUP BY category ORDER BY total DESC, category",
            (month,),
        )
        return [(r["category"],r["total"]) for r in rows]


def by_month(path, last=12):
    with db.connect(path) as conn:
        rows = conn.execute(
            "SELECT substr(spent_on, 1, 7) AS month, SUM(amount) AS total "
            "FROM expenses GROUP BY month ORDER BY month DESC LIMIT ?",
            (last,),   
        ).fetchall()
    return [(r["month"], r["total"]) for r in reversed(rows)]

def summary(path, month):
    cats = by_category(path, month)
    total = sum(paise for _, paise in cats)
    return {
        "month" : month,
        "total": total / 100,
        "categories": [
            {"category": c, "total": p / 100, "percent": round(p * 100 / total, 1)}
            for c, p in cats
        ],
    }