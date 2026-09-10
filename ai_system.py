from database.mysql_db import get_db_connection


def create_ai_system(
    company_id,
    system_name,
    purpose,
    users,
    data_used,
    deployment_location
):

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO ai_systems (
                company_id,
                system_name,
                purpose,
                users,
                data_used,
                deployment_location
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            company_id,
            system_name,
            purpose,
            users,
            data_used,
            deployment_location
        )

        cursor.execute(query, values)

        connection.commit()

        ai_system_id = cursor.lastrowid

        return ai_system_id

    except Exception as e:

        if connection:
            connection.rollback()

        print("Error creating AI system:", str(e))

        raise e

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


def get_ai_systems(company_id):

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT *
            FROM ai_systems
            WHERE company_id = %s
            ORDER BY id DESC
        """

        cursor.execute(
            query,
            (company_id,)
        )

        systems = cursor.fetchall()

        return systems

    except Exception as e:

        print("Error getting AI systems:", str(e))

        raise e

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()