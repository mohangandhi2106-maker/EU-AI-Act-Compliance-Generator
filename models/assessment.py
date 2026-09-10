from database.mysql_db import get_db_connection


def create_assessment(
    company_id,
    ai_system_id,
    employment_related,
    evaluates_people,
    personal_data,
    eu_related,
    human_oversight,
    makes_final_decision,
    additional_information
):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO assessments (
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
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    values = (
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

    cursor.execute(query, values)

    connection.commit()

    assessment_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return assessment_id