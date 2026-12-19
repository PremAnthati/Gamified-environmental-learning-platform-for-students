# API performance measurements

Measurements were run locally on arm64 macOS using Docker Desktop, two synchronous Gunicorn workers, and PostgreSQL 16. The client sent sequential authenticated requests over localhost. Each endpoint had 10 warm-up requests and 100 measured requests. The timer includes HTTP transfer and application processing. The seeded database had six modules, 12 lessons, six quizzes and three demo accounts across one classroom, plus one completed lesson, one passed attempt and one approved submission from the browser run.

| Endpoint | n | p50 ms | p95 ms |
| --- | ---: | ---: | ---: |
| `/api/v1/modules/` | 100 | 10.66 | 11.89 |
| `/api/v1/analytics/student/` | 100 | 12.74 | 13.92 |
| `/api/v1/challenges/` | 100 | 9.04 | 10.57 |
| `/api/v1/leaderboard/` | 100 | 6.80 | 7.58 |
| `/api/v1/leaderboard/?classroom=1` | 100 | 8.36 | 9.14 |

The global ranking had no opted-in scores. The classroom ranking returned the demo student's awarded points. These results describe local demo latency at concurrency one. They do not measure large rosters, simultaneous traffic, externally hosted latency, or sustained throughput.

## Reproduce

Run the setup and demo seed commands in the [README](../README.md). Use a fresh database if you want the same seeded data and rerun the browser workflow before sampling. Keep the demo password in your shell environment.

```sh
docker compose run --rm --no-deps -p 127.0.0.1:8012:8000 web \
  gunicorn prakruthi_backend.wsgi:application --no-control-socket \
  --bind 0.0.0.0:8000 --workers 2 --preload
```

```sh
python scripts/benchmark.py --base-url http://127.0.0.1:8012 --samples 100 --warmup 10 --classroom 1
```

The benchmark ranks the measurements using nearest-rank p95 and does not cache results. The APIs use pagination, indexed filters, selected related records, and scoped database aggregates. Add load tests with realistic course and classroom sizes before setting a production latency objective.
