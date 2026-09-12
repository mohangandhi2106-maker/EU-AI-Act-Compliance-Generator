from database.mysql_db import get_db_connection


# ==========================================
# CREATE EVIDENCE RECORD
# ==========================================

def create_evidence(
    company_id,
    ai_system_id,
    evidence_name,
    description="",
    file_name=None
):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO evidence (
            company_id,
            ai_system_id,
            evidence_name,
            description,
            file_name
        )
        VALUES (%s, %s, %s, %s, %s)
    """

    values = (
        company_id,
        ai_system_id,
        evidence_name,
        description,
        file_name
    )

    cursor.execute(query, values)

    connection.commit()

    evidence_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return evidence_id


# ==========================================
# GET ALL EVIDENCE FOR COMPANY
# ==========================================

def get_evidence(company_id):

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )

    query = """
        SELECT
            e.*,
            s.system_name
        FROM evidence e
        JOIN ai_systems s
            ON e.ai_system_id = s.id
        WHERE e.company_id = %s
        AND s.company_id = %s
        ORDER BY e.id DESC
    """

    cursor.execute(
        query,
        (
            company_id,
            company_id
        )
    )

    evidence_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return evidence_list


# ==========================================
# GET EVIDENCE FOR ONE AI SYSTEM
# ==========================================

def get_evidence_by_system(
    company_id,
    ai_system_id
):

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )

    query = """
        SELECT
            e.*,
            s.system_name
        FROM evidence e
        JOIN ai_systems s
            ON e.ai_system_id = s.id
        WHERE e.company_id = %s
        AND e.ai_system_id = %s
        AND s.company_id = %s
        ORDER BY e.id DESC
    """

    cursor.execute(
        query,
        (
            company_id,
            ai_system_id,
            company_id
        )
    )

    evidence_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return evidence_list


# ==========================================
# DELETE EVIDENCE
# ==========================================

def delete_evidence(
    company_id,
    evidence_id
):

    connection = get_db_connection()

    cursor = connection.cursor()

    query = """
        DELETE FROM evidence
        WHERE id = %s
        AND company_id = %s
    """

    cursor.execute(
        query,
        (
            evidence_id,
            company_id
        )
    )

    connection.commit()

    deleted = cursor.rowcount > 0

    cursor.close()
    connection.close()

    return deleted