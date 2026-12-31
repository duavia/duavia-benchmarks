# Duavia API benchmarks for OpenAPI contract retrieval

Measure how long partner clients take to fetch an authenticated OpenAPI contract from Duavia over HTTPS. This Python benchmark reports requests per second, median latency and p95 latency for `GET /api/openapi.json` at a chosen concurrency level.

### Authenticated OpenAPI contract

The measurement below used the PHP edition at [060700a](https://github.com/duavia/duavia-php/commit/060700a), MySQL 8.4 and a fresh connection with no object grants. The client ran on the application host and reached the public development endpoint over HTTPS through Cloudflare and the private origin relay. Each client opened its own connection and reused it where possible. Time includes TLS connection setup, reading the body and decoding JSON.

| UTC date | HTTP 200 | Clients | Bytes per response | Elapsed | Requests/s | Median | p95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-31 14:10:44 | 100/100 | 4 | 4,310 | 1.116 s | 89.58 | 39.08 ms | 61.84 ms |

This run measures contract retrieval only. It gives no estimate of CDC throughput, write latency or a production service level. The temporary credential and connection were deleted after measurement.

### Reproduce

Use Python 3.10+ and provide a valid bearer token in the DUAVIA_TOKEN environment variable. Use an endpoint you operate and select a request count and client count that fit its limits.

```powershell
python benchmark.py $env:DUAVIA_API --requests 100 --clients 4
```

DUAVIA_API is the HTTPS base URL ending in /api. A failed request stops the measurement. The script prints aggregate values without tokens, records or object names.
