from database.mysql_db import get_db_connection


def get_monitoring_records(company_id):

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )


    query = """

        SELECT
            monitoring.*,
            ai_systems.system_name

        FROM monitoring

        JOIN ai_systems

        ON monitoring.ai_system_id = ai_systems.id

        WHERE monitoring.company_id = %s

        ORDER BY monitoring.id DESC

    """


    cursor.execute(
        query,
        (company_id,)
    )


    records = cursor.fetchall()


    cursor.close()

    connection.close()


    return records