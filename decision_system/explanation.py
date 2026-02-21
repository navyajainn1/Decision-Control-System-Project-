def generate_explanation(
    ml_prediction,
    ml_confidence,
    confidence_zone,
    transaction_amount,
    final_decision
):
    reasons = []

    reasons.append(
        f"ML predicted {ml_prediction} with confidence {ml_confidence:.2f} "
        f"({confidence_zone})"
    )

    if transaction_amount > 50000:
        reasons.append("Transaction amount flagged as HIGH_RISK")

    if confidence_zone == "MEDIUM_CONFIDENCE":
        reasons.append("Medium confidence requires human review")

    if confidence_zone == "LOW_CONFIDENCE":
        reasons.append("Low confidence automatically rejected")

    if ml_prediction != final_decision:
        reasons.append("Final decision overridden by risk control engine")
    else:
        reasons.append("ML decision accepted by control engine")

    return reasons
