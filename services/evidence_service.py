from database.mysql_db import get_db_connection


def get_evidence(company_id):

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )


    query = """

        SELECT
            evidence.*,
            ai_systems.system_name

        FROM evidence

        JOIN ai_systems

        ON evidence.ai_system_id = ai_systems.id

        WHERE evidence.company_id = %s

        ORDER BY evidence.id DESC

    """


    cursor.execute(
        query,
        (company_id,)
    )


    evidence = cursor.fetchall()


    cursor.close()

    connection.close()


    return evidence