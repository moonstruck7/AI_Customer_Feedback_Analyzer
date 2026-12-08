"""Volume and sentiment anomaly detection using z-score over 28-day baseline."""

BASELINE_DAYS = 28


def detect_anomaly(series: list[float], current_value: float) -> dict[str, float | bool]:
    """Compute z-score against the 28-day baseline and flag anomalies."""
    raise NotImplementedError("Anomaly detection not implemented yet.")
