# data-anomaly-zscore

Rolling Z-score, MAD modified Z-score, and EWMA residual anomaly detector for metric streams with configurable windows and thresholds. Built with Python for data pipelines, data quality, and analytics, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Metric spikes hide in dashboards until they page someone. This detector scores each point against its trailing window three ways — classic Z, robust MAD, and EWMA residuals — and flags threshold breaches.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Detect spikes in a series:

```bash
data-anomaly-zscore metrics.json --window 20 --threshold 3.5
```

3. Robust MAD mode as JSON:

```bash
data-anomaly-zscore metrics.json --method mad --json
```

## Architecture

Scores compare each value with the trailing window (excluding the point itself). EWMA uses the residual scaled by window standard deviation. Constant windows score 0 to avoid divide-by-zero false alarms.

## Usage

```python
from data_anomaly_zscore import detect_anomalies

report = detect_anomalies(values, window=20, method="mad")
print(report["anomalies"])
```

CLI flags: positional `series` (or `-`), `--field`, `--method {zscore,mad,ewma}`, `--window`, `--threshold`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
