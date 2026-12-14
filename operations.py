"""Revenue workflow|Run workflow|Enter comma-separated order amounts in cents. Parallel tasks calculate gross sales and order count before the summary runs."""
from workflow import run

DEFAULTS = dict(orders="3500, 7500, 1200", workers="3")


def execute(orders, workers):
    values = [int(n) for n in orders.split(",")]
    if not 1 <= int(workers) <= 8 or not all(0 <= n <= 10**12 for n in values):
        raise ValueError("Use 1–8 workers and nonnegative amounts up to 10^12")
    tasks = {
        "orders": ([], lambda _: values),
        "gross": (["orders"], lambda data: sum(data["orders"])),
        "count": (["orders"], lambda data: len(data["orders"])),
        "mean_cents": (["gross", "count"], lambda d: round(d["gross"] / d["count"], 2)),
    }
    results, errors = run(tasks, int(workers))
    return dict(results=results, errors=errors)
