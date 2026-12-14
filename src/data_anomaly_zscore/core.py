"""Rolling Z-score, MAD, and EWMA anomaly detection for metric streams."""

from __future__ import annotations

import statistics


class AnomalyDetector:
    def __init__(self, window=20, z_threshold=3.5, method="zscore", ewma_alpha=0.2):
        if window < 2:
            raise ValueError("window must be at least 2")
        if method not in {"zscore", "mad", "ewma"}:
            raise ValueError(f"unknown method: {method}")
        self.window = int(window)
        self.z_threshold = float(z_threshold)
        self.method = method
        self.ewma_alpha = float(ewma_alpha)

    def _score(self, history, value, ewma):
        if self.method == "mad":
            med = statistics.median(history)
            mad = statistics.median([abs(x - med) for x in history])
            if mad == 0:
                return 0.0
            return 0.6745 * (value - med) / mad
        if self.method == "ewma":
            return value - ewma
        mean = statistics.fmean(history)
        std = statistics.pstdev(history) if len(history) > 1 else 0.0
        if std == 0:
            return 0.0
        return (value - mean) / std

    def detect(self, values):
        series = [float(v) for v in values or []]
        results = []
        ewma = None
        for index, value in enumerate(series):
            history = series[max(0, index - self.window) : index]
            score = None
            anomalous = False
            if len(history) >= 2:
                if self.method == "ewma":
                    score = round(value - ewma, 6) if ewma is not None else 0.0
                    scale = statistics.pstdev(history) if len(history) > 1 else 0.0
                    zscore = abs(score) / scale if scale else 0.0
                    anomalous = zscore >= self.z_threshold
                else:
                    score = round(self._score(history, value, ewma), 6)
                    anomalous = abs(score) >= self.z_threshold
            results.append({"index": index, "value": value, "score": score, "anomaly": anomalous})
            ewma = value if ewma is None else self.ewma_alpha * value + (1 - self.ewma_alpha) * ewma
        return {
            "method": self.method,
            "window": self.window,
            "threshold": self.z_threshold,
            "results": results,
            "anomalies": [r for r in results if r["anomaly"]],
        }


def detect_anomalies(values, **kwargs):
    return AnomalyDetector(**kwargs).detect(values)
