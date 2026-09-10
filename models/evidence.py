from database.mysql_db import get_db_connection


def create_evidence(
    company_id,
    ai_system_id,
    evidence_name,
    description,
    file_name
):

    connection = get_db_connection()

    cursor = connection.cursor()


    query = """

        INSERT INTO evidence (

            company_id,
            ai_system_id,
            evidence_name,
            description,
            file_name

        )

        VALUES (%s, %s, %s, %s, %s)

    """


    values = (

        company_id,
        ai_system_id,
        evidence_name,
        description,
        file_name

    )


    cursor.execute(query, values)

    connection.commit()


    cursor.close()

    connection.close()