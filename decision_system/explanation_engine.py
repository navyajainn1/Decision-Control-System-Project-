def generate_explanation(
    ml_prediction,
    ml_confidence,
    confidence_zone,
    transaction_amount,
    final_decision
):
    reasons = []

    # ML confidence explanation
    reasons.append(
        f"ML predicted {ml_prediction} with confidence {ml_confidence:.2f} "
        f"({confidence_zone})"
    )

    # Risk explanation
    if transaction_amount > 50000:
        reasons.append("Transaction amount classified as HIGH_RISK")

    # Override explanation
    if ml_prediction != final_decision:
        reasons.append(
            f"ML decision overridden by risk control rules"
        )
    else:
        reasons.append(
            "ML decision accepted by control engine"
        )

    return reasons
