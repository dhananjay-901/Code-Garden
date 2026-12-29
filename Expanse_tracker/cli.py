import argparse
import os
import sys
from datetime import date
from pathlib import Path

from . import analytics, charts, core, db

def build_parser():
    parser = argparse.ArgumentParser(prog="tracker", description="expense tracker")
    parser.add_argument("--db", default=os.getenv("EXPENSE_DB", "expense.db"))
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help = "log an expense")
    add.add_argument("amount")
    add.add_argument("description")
    add.add_argument("-c", "--category", help ="overwrite auto-categorization")
    add.add_argument("-d", "--date", help="YYYY-MM-DD, default = today")

    this_month = date.today().strftime("%Y-%m")
    for name, text in [("list", "show expense"), ("report", "category totals"), ("chart", "Save PNG charts")]:
        p = sub.add_parser(name, help=text)
        p.add_argument("-m", "--month", default=this_month, help = "YYYY-MM")
    delete = sub.add_parser("delete", help = "remove an expense")
    delete.add_argument("id", type = int)
    return parser

def run(args):
    if args.command == "add":
        e = core.record(args.db, args.amount, args.description, args.category, args.date)
        print(f"Saved #{e['id']}: ₹{e['amount']:,.2f} [{e['category']}] on {e['spent_on']}")

    elif args.command == "delete":
        with db.connect(args.db) as conn:
            if not db.delete_expense(conn, args.id):
                raise LookupError(f"no expense with id {args.id}")
        print(f"deleted{args.id}")
    
    else:
        month = core.check_month(args.month)
        if args.command == "list":
            with db.connect(args.db) as conn:
                for e in db.list_expenses(conn, month):
                    print(f"{e['id']:>4} {e['spent_on']} ₹{e['amount'] / 100:>10,.2f} " f"{e['category']:<14}{e['description']}")

        elif args.command == "report":
            report = analytics.summary(args.db, month)
            for c in report["Categories"]:
                print(f"{c['category']:<14}₹{c['total']:>10,.2f} {c['percent']:>5}%") 
            print(f"{'TOTAL':<14}₹{report['total']:>10,.2f}") 

        else:
            out = Path("charts")
            out.mkdir(exist_ok=True)
            for name, png in  [(f"categories-{month}.png", charts.category_chart(args.db, month)), ("trend.png", charts.trend_chart(args.db))]:
                (out/name).write_bytes(png)
                print(f"wrote {out/name}")

def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args()
    try: 
        run(args)
    except (ValueError, LookupError) as error:
        print(f"error : {error}", file = sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()