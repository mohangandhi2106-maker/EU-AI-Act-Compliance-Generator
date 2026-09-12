from database.mysql_db import get_db_connection


# ==========================================
# CREATE MONITORING RECORD
# ==========================================

def create_monitoring_record(
    company_id,
    ai_system_id,
    monitoring_type,
    status,
    notes=""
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

    monitoring_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return monitoring_id


# ==========================================
# GET MONITORING RECORDS
# ==========================================

def get_monitoring_records(company_id, ai_system_id=None):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if ai_system_id is not None:

        query = """
            SELECT *
            FROM monitoring
            WHERE company_id = %s
            AND ai_system_id = %s
            ORDER BY id DESC
        """

        cursor.execute(
            query,
            (
                company_id,
                ai_system_id
            )
        )

    else:

        query = """
            SELECT
                m.*,
                s.system_name
            FROM monitoring m
            JOIN ai_systems s
                ON m.ai_system_id = s.id
            WHERE m.company_id = %s
            AND s.company_id = %s
            ORDER BY m.id DESC
        """

        cursor.execute(
            query,
            (
                company_id,
                company_id
            )
        )

    records = cursor.fetchall()

    cursor.close()
    connection.close()

    return records


# ==========================================
# UPDATE MONITORING STATUS
# ==========================================

def update_monitoring_status(
    company_id,
    monitoring_id,
    status,
    notes=None
):
    connection = get_db_connection()
    cursor = connection.cursor()

    if notes is None:

        query = """
            UPDATE monitoring
            SET status = %s
            WHERE id = %s
            AND company_id = %s
        """

        values = (
            status,
            monitoring_id,
            company_id
        )

    else:

        query = """
            UPDATE monitoring
            SET
                status = %s,
                notes = %s
            WHERE id = %s
            AND company_id = %s
        """

        values = (
            status,
            notes,
            monitoring_id,
            company_id
        )

    cursor.execute(
        query,
        values
    )

    connection.commit()

    updated = cursor.rowcount > 0

    cursor.close()
    connection.close()

    return updated


# ==========================================
# DELETE MONITORING RECORD
# ==========================================

def delete_monitoring_record(
    company_id,
    monitoring_id
):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        DELETE FROM monitoring
        WHERE id = %s
        AND company_id = %s
    """

    cursor.execute(
        query,
        (
            monitoring_id,
            company_id
        )
    )

    connection.commit()

    deleted = cursor.rowcount > 0

    cursor.close()
    connection.close()

    return deleted