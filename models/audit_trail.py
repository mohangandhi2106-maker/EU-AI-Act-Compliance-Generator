from database.mysql_db import get_db_connection


def create_audit_log(

    company_id,
    user_id,
    action,
    details

):

    connection = get_db_connection()

    cursor = connection.cursor()


    query = """

        INSERT INTO audit_trail (

            company_id,
            user_id,
            action,
            details

        )

        VALUES (%s, %s, %s, %s)

    """


    values = (

        company_id,
        user_id,
        action,
        details

    )


    cursor.execute(query, values)

    connection.commit()


    cursor.close()

    connection.close()