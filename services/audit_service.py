from database.mysql_db import get_db_connection


# ==========================================
# CREATE AUDIT LOG
# ==========================================

def create_audit_log(
    company_id,
    user_id,
    action,
    details=""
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

    cursor.execute(
        query,
        values
    )

    connection.commit()

    audit_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return audit_id


# ==========================================
# GET AUDIT TRAIL
# ==========================================

def get_audit_logs(company_id):

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )

    query = """
        SELECT
            a.id,
            a.company_id,
            a.user_id,
            a.action,
            a.details,
            a.created_at,
            u.name AS user_name
        FROM audit_trail a
        JOIN users u
            ON a.user_id = u.id
        WHERE a.company_id = %s
        ORDER BY a.id DESC
    """

    cursor.execute(
        query,
        (company_id,)
    )

    logs = cursor.fetchall()

    cursor.close()
    connection.close()

    return logs


# ==========================================
# GET RECENT AUDIT LOGS
# ==========================================

def get_recent_audit_logs(
    company_id,
    limit=20
):

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )

    query = f"""
        SELECT
            a.id,
            a.company_id,
            a.user_id,
            a.action,
            a.details,
            a.created_at,
            u.name AS user_name
        FROM audit_trail a
        JOIN users u
            ON a.user_id = u.id
        WHERE a.company_id = %s
        ORDER BY a.id DESC
        LIMIT {int(limit)}
    """

    cursor.execute(
        query,
        (company_id,)
    )

    logs = cursor.fetchall()

    cursor.close()
    connection.close()

    return logs