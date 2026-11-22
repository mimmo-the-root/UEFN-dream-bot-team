# Load report (T-033)

`tools/load_report.py` answers one question about the router's ledger: which providers carried the load, how often they failed, and how many tokens they used. It makes no provider calls and never reads a key.

```
python tools/load_report.py --input tests/fixtures/load-simulated-usage.json --simulated
python tools/load_report.py --input ~/.dream-router/usage.json
python tools/load_report.py --input ~/.dream-router/usage.json --usage-72h ~/.dream-router/usage-72h.json --json
```

`--input` accepts `usage.json` (monthly totals per `provider/model`), `--usage-72h` accepts the router's hourly buckets. Providers are grouped by the `provider` field, so two models of the same gateway count as one provider. The top three are the three providers with the most requests; their share is printed both for requests and for tokens. Error rate is `errors / requests`, tokens are input plus output.

```
LOAD REPORT data=simulated source=load-simulated-usage.json window=month
top3=groq, kilo, openrouter
top3_share requests=95.0% tokens=96.5%
...
total providers=4 models=6 requests=100 errors=10 error_rate=10.0% tokens=347000
Simulated fixture, not measured.
No live provider calls; no keys read or printed.
```

The example above is simulated data from `tests/fixtures/load-simulated-usage.json`; `--simulated` is what makes that explicit. A run without it is labelled `data=provided`: the numbers are only as real as the file passed in. The real probes of 2026-11-20 (airforce HTTP 403, orcarouter HTTP 402) belong to `tools/provider_scan.py`; they are not load measurements and are not mixed into this report.

Tests: `python tests/test_load_report.py` and `python tests/run_all.py`. The tests use fixtures in a temp folder and touch no live provider.
