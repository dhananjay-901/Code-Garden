if __package__:
    from . import core
else:
    import core
SAMPLES = [
 ("2026-10-03", "18000", "rent"), ("2026-10-12", "2300", "groceries"),
 ("2026-10-20", "450", "uber"), ("2026-11-03", "18000", "rent"),
 ("2026-11-09", "3100", "bigbasket order"), ("2026-11-15", "900", "movie night"),
 ("2026-11-22", "1200", "doctor visit"), ("2026-12-02", "18000", "rent"),
 ("2026-12-05", "649", "netflix"), ("2026-12-11", "2750", "vegetables and milk"),
 ("2026-12-18", "820", "dinner with friends"), ("2026-12-24", "1500", "petrol"),
]
for day, amount, what in SAMPLES:
 core.record("expenses.db", amount, what, spent_on=day)
print(f"Added {len(SAMPLES)} expenses")
