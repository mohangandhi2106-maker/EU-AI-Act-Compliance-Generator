from database.mysql_db import get_db_connection

from models.assessment import create_assessment
from models.compliance_task import create_compliance_task

from rules.risk_engine import classify_risk
from rules.obligations import get_obligations

from agents.compliance_agent import get_compliance_response


def run_assessment(
    company_id,
    ai_system_id,
    employment_related,
    evaluates_people,
    personal_data,
    eu_related,
    human_oversight,
    makes_final_decision,
    additional_information=""
):
    """
    Create an assessment, calculate preliminary risk,
    generate potentially applicable requirements,
    create checklist tasks, and generate AI explanation.
    """

    # ==========================================
    # CREATE ASSESSMENT
    # ==========================================

    assessment_id = create_assessment(
        company_id,
        ai_system_id,
        employment_related,
        evaluates_people,
        personal_data,
        eu_related,
        human_oversight,
        makes_final_decision,
        additional_information
    )

    # ==========================================
    # RISK CLASSIFICATION
    # ==========================================

    risk_level = classify_risk(
        employment_related,
        evaluates_people,
        personal_data,
        eu_related,
        human_oversight,
        makes_final_decision
    )

    # ==========================================
    # GET OBLIGATIONS
    # ==========================================

    obligations = get_obligations(
        employment_related,
        evaluates_people,
        personal_data,
        eu_related,
        human_oversight,
        makes_final_decision
    )

    # ==========================================
    # CREATE COMPLIANCE TASKS
    # ==========================================

    for obligation in obligations:

        create_compliance_task(
            company_id=company_id,
            ai_system_id=ai_system_id,
            assessment_id=assessment_id,
            task_title=obligation["title"],
            task_description=obligation["description"],
            priority=obligation["priority"]
        )

    # ==========================================
    # GET AI SYSTEM NAME
    # ==========================================

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT system_name
        FROM ai_systems
        WHERE id = %s
        AND company_id = %s
        """,
        (
            ai_system_id,
            company_id
        )
    )

    ai_system = cursor.fetchone()

    cursor.close()
    connection.close()

    system_name = (
        ai_system["system_name"]
        if ai_system
        else "Unknown AI System"
    )

    # ==========================================
    # AI EXPLANATION
    # ==========================================

    ai_explanation = get_compliance_response(

        f"""
AI System: {system_name}

Preliminary Risk Level: {risk_level}

Potentially Applicable Requirements:

{obligations}

Explain these assessment results in simple language.

Explain why these requirements may be relevant.

Do not make a definitive legal classification.

Recommend human or legal review where appropriate.
"""
    )

    # ==========================================
    # RETURN RESULT
    # ==========================================

    return {
        "assessment_id": assessment_id,
        "system_name": system_name,
        "risk_level": risk_level,
        "obligations": obligations,
        "ai_explanation": ai_explanation
    }