from database.mysql_db import get_db_connection


def create_compliance_task(
    company_id,
    ai_system_id,
    assessment_id,
    task_title,
    task_description,
    priority
):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO compliance_tasks (
            company_id,
            ai_system_id,
            assessment_id,
            task_title,
            task_description,
            priority
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    values = (
        company_id,
        ai_system_id,
        assessment_id,
        task_title,
        task_description,
        priority
    )

    cursor.execute(query, values)
    connection.commit()

    task_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return task_id