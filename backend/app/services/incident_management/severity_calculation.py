
def calculate_severity(anomalies, log_records):
    """
    Calculate incident severity using anomaly count,
    log levels and anomaly scores.

    Returns:
        Critical, High, Medium or Low
    """

    if not anomalies:
        return "Low"

    total_anomalies = len(anomalies)

    critical_count = 0
    error_count = 0
    warning_count = 0

    scores = []

    for anomaly, log_record in zip(anomalies, log_records):

        level = (log_record.level or "").upper()

        if level == "CRITICAL":
            critical_count += 1

        elif level == "ERROR":
            error_count += 1

        elif level in ("WARNING", "WARN"):
            warning_count += 1

        if anomaly.anomaly_score is not None:
            scores.append(float(anomaly.anomaly_score))

    average_score = (
        sum(scores) / len(scores)
        if scores else 0.0
    )

    # Critical logs indicate the highest severity.
    if critical_count >= 1:
        return "Critical"

    # Multiple error logs or a large anomaly cluster.
    if error_count >= 3 or total_anomalies >= 20:
        return "High"

    # A smaller error cluster or multiple warnings.
    if error_count >= 1 or warning_count >= 3:
        return "Medium"

    # Use anomaly score as a supporting signal.
    if average_score >= 0.8 or total_anomalies >= 5:
        return "High"

    if average_score >= 0.5 or warning_count >= 1:
        return "Medium"

    return "Low"
