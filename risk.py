def risk_level(max_window_count: int, threshold: int) -> str:
    if max_window_count >= 3 * threshold:
        return "high"
    if max_window_count >= 2 * threshold:
        return "medium"
    return "low"