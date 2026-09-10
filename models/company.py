from database.mysql_db import get_db_connection


def create_company(company_name):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO companies (company_name)
        VALUES (%s)
    """

    cursor.execute(query, (company_name,))
    company_id = cursor.lastrowid

    connection.commit()

    cursor.close()
    connection.close()

    return company_id