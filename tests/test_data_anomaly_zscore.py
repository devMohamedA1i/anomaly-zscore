import json

from data_anomaly_zscore import detect_anomalies
from data_anomaly_zscore.cli import main

SERIES = [10, 11, 9, 10, 11, 10, 9, 10, 11, 100, 10, 11, 9, 10]


def test_zscore_spike():
    report = detect_anomalies(SERIES, window=5, z_threshold=2.0)
    indices = [r["index"] for r in report["anomalies"]]
    assert 9 in indices


def test_mad_and_ewma():
    mad = detect_anomalies(SERIES, window=8, z_threshold=3.5, method="mad")
    assert any(r["index"] == 9 for r in mad["anomalies"])
    ewma = detect_anomalies(SERIES, window=8, z_threshold=3.0, method="ewma")
    assert any(r["index"] == 9 for r in ewma["anomalies"])


def test_cli(tmp_path, capsys):
    series = tmp_path / "s.json"
    series.write_text(json.dumps([{"value": v} for v in SERIES]))
    assert main([str(series), "--window", "5", "--threshold", "2", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["anomalies"]
