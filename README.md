# FlowForge-Distributed-Workflow-Engine


Execute a directed acyclic graph of Python tasks with concurrent workers, transient retries and downstream failure isolation.

## Run the examples and tests

Python 3.11+ with the standard library. From the repository root run

```sh
python -m doctest -v examples.txt
```

## Example session

```pycon
>>> from workflow import *
>>> run({"a": ([], lambda _: 3), "b": (["a"], lambda x: x["a"] * 2)})
({'a': 3, 'b': 6}, {})
>>> run({"a": ([], lambda _: 1/0), "b": (["a"], sum)})
({}, {'a': 'ZeroDivisionError', 'b': 'skipped'})
>>> run({"a": (["missing"], sum)})
Traceback (most recent call last):
...
ValueError: Unknown dependency
>>> calls = iter([0, 7])
>>> def flaky(_):
...     n = next(calls)
...     if not n: raise TimeoutError()
...     return n
...
>>> run({"fetch": ([], flaky)})
({'fetch': 7}, {})
```

## Design and limits

Workers run in one process. Tasks should be idempotent. Only TimeoutError triggers retry. Results are in memory.

This standalone engineering demo runs without a Salesforce org.
