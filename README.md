# SATRN Python client

Read the public AI Agent Security Dashboard at [satrn.org](https://satrn.org/) from Python 3.10 or later. No API key or third-party runtime dependencies.

```sh
python -m pip install satrn
```

```python
from satrn import Client

client = Client()
stats = client.get_stats()
feed = client.get_feed(limit=5)

print(stats["observations"], stats["gaps"])
for record in feed["entries"]:
    print(record["at"], record["category"], record["outcome"])
```

Both methods return the public API's JSON objects as dictionaries. Feed limits range from 1 to 50. Use `Client(timeout=5)` to change the request timeout in seconds. Catch `satrn.SATRNError` for HTTP, connection, timeout, and response errors. HTTP failures include the response code in `status_code`.

Use `mode`, `source`, and `publishedAt` to check provenance before combining responses. Preview data uses `mode="demo"`. See the [API data guide](https://satrn.org/dashboard/data/) for field definitions and publication details.

## Command line

```sh
satrn stats
satrn feed --limit 5
```

Each command writes JSON to standard output. `python -m satrn` runs the same CLI.
