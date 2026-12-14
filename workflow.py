"""Execute a directed acyclic graph of Python tasks with concurrent workers, transient retries and downstream failure isolation."""

from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from graphlib import TopologicalSorter


def run(tasks, workers=4, retries=1):
    """Map task names to (dependencies, callable). Each callable receives a dict."""
    if retries < 0:
        raise ValueError("Negative retries")
    graph = TopologicalSorter({k: deps for k, (deps, fn) in tasks.items()})
    graph.prepare()
    if any(d not in tasks for deps, fn in tasks.values() for d in deps):
        raise ValueError("Unknown dependency")
    results, errors, pending = {}, {}, {}

    def invoke(fn, inputs):
        for attempt in range(retries + 1):
            try:
                return fn(inputs)
            except TimeoutError:
                if attempt == retries:
                    raise

    with ThreadPoolExecutor(workers) as pool:
        while graph.is_active():
            for key in graph.get_ready():
                deps, fn = tasks[key]
                if any(d in errors for d in deps):
                    errors[key] = "skipped"
                    graph.done(key)
                else:
                    inputs = {d: results[d] for d in deps}
                    pending[pool.submit(invoke, fn, inputs)] = key
            if pending:
                for future in wait(pending, return_when=FIRST_COMPLETED).done:
                    key = pending.pop(future)
                    try:
                        results[key] = future.result()
                    except Exception as exc:
                        errors[key] = type(exc).__name__
                    graph.done(key)
    return results, errors
