from database.mysql_db import get_db_connection
from werkzeug.security import generate_password_hash


def create_user(company_id, name, email, password):
    connection = get_db_connection()
    cursor = connection.cursor()

    hashed_password = generate_password_hash(password)

    query = """
        INSERT INTO users (company_id, name, email, password)
        VALUES (%s, %s, %s, %s)
    """

    cursor.execute(
        query,
        (company_id, name, email, hashed_password)
    )

    connection.commit()

    cursor.close()
    connection.close()