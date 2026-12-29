from io import BytesIO
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from . import analytics

def _to_png(fig):
    buffer = BytesIO()
    FigureCanvasAgg(fig)
    fig.savefig(buffer, format="png", dpi = 150)
    return buffer.getvalue()

def category_chart(path, month):
    data = analytics.by_category(path, month)
    if not data:
        raise LookupError(f"no expenses in {month}")
    names = [c for c, _ in data]
    values = [p/100 for _, p in data]

    fig = Figure(figsize=(8, 4.5), layout="constrained")
    ax = fig.subplots()
    bars = ax.barh(names, values)
    ax.invert_yaxis()
    ax.bar_label(bars, labels=[f"₹{v:,.0f}" for v in values], padding=3)
    ax.margins(x = 0.15)
    ax.set_title(f"spending by category, {month}")
    ax.set_xlabel("dollars")
    return _to_png(fig)

def trend_chart(path, last = 12):
    data = analytics.by_month(path, last)
    if not data:
        raise LookupError("no expenses yet")
    months = [m for m, _ in data]
    values  = [p/100 for _, p in data]

    fig = Figure(figsize=(8, 4.5), layout="constrained")
    ax = fig.subplots()
    bars = ax.bar(months, values)
    ax.bar_label(bars, labels=[f"₹{v:,.0f}" for v in values], padding=3)
    ax.margins(y=0.1)
    ax.set_title("Monthly spending")
    ax.set_ylabel("Rupees")
    ax.tick_params(axis="x", rotation=45)
    return _to_png(fig)

