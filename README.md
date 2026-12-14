# FlowForge-Distributed-Workflow-Engine


Execute a directed acyclic graph of Python tasks with concurrent workers, transient retries and downstream failure isolation.

## Revenue workflow

Enter comma-separated order amounts in cents. Parallel tasks calculate gross sales and order count before the summary runs.

Start with Python 3.11 or later. No third-party packages are required.

```sh
python server.py
```

Open [the dashboard](http://127.0.0.1:8080) and select **Run workflow**. Set PORT to run multiple projects on separate ports. Each submission calls the same API as this example.

```sh
curl -X POST http://127.0.0.1:8080/api/run -H 'Content-Type: application/json' -d '{"orders": "3500, 7500, 1200", "workers": "3"}'
```

All fields are required strings. Invalid bodies return 400, oversized requests 413, unsupported media types 415 and operation validation errors 422. GET /health checks liveness. GET /metrics reports process-local operation counts and last latency, including queue time. Rejected counts cover operation failures after parsing.

## Container and verification

```sh
docker build -t flowforge .
docker run --rm -p 127.0.0.1:8080:8080 -v flowforge-data:/data flowforge
python -m unittest -v
python -m doctest -v examples.txt
```

The container runs as UID 10001. CI runs both suites, builds the image and checks its HTTP endpoint. Integration tests use a temporary working directory.

## Operating limits

This single-process console serializes operations. Keep the unauthenticated interface on localhost and use synthetic data. Add identity, access controls and a production HTTP server before exposing it to other users. Runtime changes reset on restart.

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
