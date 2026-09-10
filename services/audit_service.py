from database.mysql_db import get_db_connection


def get_audit_logs(company_id):

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )


    query = """

        SELECT *

        FROM audit_trail

        WHERE company_id = %s

        ORDER BY id DESC

    """


    cursor.execute(
        query,
        (company_id,)
    )


    logs = cursor.fetchall()


    cursor.close()

    connection.close()


    return logs