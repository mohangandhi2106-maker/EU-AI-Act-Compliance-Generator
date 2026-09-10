from database.mysql_db import get_db_connection


def create_monitoring_record(

    company_id,
    ai_system_id,
    monitoring_type,
    status,
    notes

):

    connection = get_db_connection()

    cursor = connection.cursor()


    query = """

        INSERT INTO monitoring (

            company_id,
            ai_system_id,
            monitoring_type,
            status,
            notes

        )

        VALUES (%s, %s, %s, %s, %s)

    """


    values = (

        company_id,
        ai_system_id,
        monitoring_type,
        status,
        notes

    )


    cursor.execute(query, values)

    connection.commit()


    cursor.close()

    connection.close()