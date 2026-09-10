def classify_risk(
    employment_related,
    evaluates_people,
    personal_data,
    eu_related,
    human_oversight,
    makes_final_decision
):

    if employment_related == 1 or makes_final_decision == 1:
        return "Potentially High Risk"

    elif evaluates_people == 1 or personal_data == 1:
        return "Potentially Limited Risk"

    else:
        return "Potentially Minimal Risk"