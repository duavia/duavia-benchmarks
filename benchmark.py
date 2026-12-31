import argparse
import concurrent.futures
import http.client
import json
import math
import os
import statistics
import time
from datetime import datetime, timezone
from urllib.parse import urlsplit


def run(url, count, workers):
    target = urlsplit(url)
    if target.scheme != "https" or target.path != "/api" or target.username or target.query or target.fragment:
        raise ValueError("Provide the HTTPS base URL ending in /api")
    token = os.environ["DUAVIA_TOKEN"]
    headers = {"Authorization": "Bearer " + token, "Accept": "application/json"}

    def fetch(n):
        latencies = []
        size = 0
        client = http.client.HTTPSConnection(target.hostname, target.port, timeout=30)
        try:
            for _ in range(n):
                started = time.perf_counter()
                client.request("GET", "/api/openapi.json", headers=headers)
                response = client.getresponse()
                data = response.read()
                if response.status != 200 or "openapi" not in json.loads(data):
                    raise RuntimeError(f"Invalid contract response, HTTP {response.status}")
                latencies.append((time.perf_counter() - started) * 1000)
                size += len(data)
        finally:
            client.close()
        return latencies, size

    if not 1 <= workers <= min(16, count) or count > 10000:
        raise ValueError("Choose 1 to 16 clients and up to 10000 requests")
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        started = time.perf_counter()
        samples = list(pool.map(fetch, [len(range(i, count, workers)) for i in range(workers)]))
        seconds = time.perf_counter() - started
    times = sorted(t for batch, _ in samples for t in batch)
    return dict(utc=datetime.now(timezone.utc).isoformat(), operation="GET /api/openapi.json",
                requests=len(times), clients=workers, bytes=sum(s for _, s in samples),
                seconds=round(seconds, 3), requests_per_second=round(len(times) / seconds, 2),
                median_ms=round(statistics.median(times), 2), p95_ms=round(times[math.ceil(.95 * len(times)) - 1], 2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--requests", type=int, default=100)
    parser.add_argument("--clients", type=int, default=4)
    args = parser.parse_args()
    print(json.dumps(run(args.url, args.requests, args.clients), indent=2))
