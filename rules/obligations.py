def get_obligations(
    employment_related,
    evaluates_people,
    personal_data,
    eu_related,
    human_oversight,
    makes_final_decision
):

    obligations = []

    if employment_related == 1:
        obligations.append({
            "title": "Risk Management Review",
            "description": "Review and document the risk management process.",
            "priority": "High"
        })

    if evaluates_people == 1:
        obligations.append({
            "title": "Transparency Review",
            "description": "Review transparency and information requirements.",
            "priority": "Medium"
        })

    if personal_data == 1:
        obligations.append({
            "title": "Data Governance Review",
            "description": "Review data governance and data protection requirements.",
            "priority": "Medium"
        })

    if makes_final_decision == 1:
        obligations.append({
            "title": "Human Oversight Review",
            "description": "Review human oversight and decision-making safeguards.",
            "priority": "High"
        })

    if eu_related == 1:
        obligations.append({
            "title": "EU AI Act Applicability Review",
            "description": "Review whether relevant EU AI Act requirements apply.",
            "priority": "High"
        })

    if not obligations:
        obligations.append({
            "title": "General Compliance Review",
            "description": "Review the AI system against potentially applicable requirements.",
            "priority": "Low"
        })

    return obligations