from flask import (
    Flask,
    render_template,
    request,
    session,
    redirect,
    url_for,
    send_file
)

from database.mysql_db import get_db_connection

from models.company import create_company
from models.user import create_user
from models.assessment import create_assessment
from models.compliance_task import create_compliance_task

from rules.risk_engine import classify_risk
from rules.obligations import get_obligations

from services.document_generator import generate_compliance_pdf

from agents.compliance_agent import get_compliance_response

from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

from ai_system import create_ai_system, get_ai_systems

from services.assessment_service import run_assessment

from services.evidence_service import (
    create_evidence,
    get_evidence
)

from services.monitoring_service import (
    get_monitoring_records
)

from services.audit_service import (
    create_audit_log,
    get_audit_logs
)

import os
from uuid import uuid4


# ==========================================
# FLASK APP
# ==========================================

app = Flask(__name__)

app.secret_key = "eu-ai-compliance-secret-key"


# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():

    return redirect(
        url_for("login")
    )


# ==========================================
# DATABASE TEST
# ==========================================

@app.route("/test-db")
def test_db():

    try:

        connection = get_db_connection()

        if connection.is_connected():

            connection.close()

            return "MySQL database connected successfully!"

        return "Database connection failed!"

    except Exception as e:

        return f"Database connection failed: {str(e)}"


# ==========================================
# REGISTER
# ==========================================

@app.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        company_name = request.form["company_name"]
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        try:

            company_id = create_company(
                company_name
            )

            create_user(
                company_id,
                name,
                email,
                password
            )

            return redirect(
                url_for("login")
            )

        except Exception as e:

            return (
                f"Registration failed: {str(e)}"
            )

    return render_template(
        "register.html"
    )


# ==========================================
# LOGIN
# ==========================================

@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        try:

            connection = get_db_connection()

            cursor = connection.cursor(
                dictionary=True
            )

            query = """
                SELECT *
                FROM users
                WHERE email = %s
            """

            cursor.execute(
                query,
                (email,)
            )

            user = cursor.fetchone()

            cursor.close()
            connection.close()

            if user:

                if check_password_hash(
                    user["password"],
                    password
                ):

                    session["user_id"] = user["id"]
                    session["company_id"] = user["company_id"]
                    session["user_name"] = user["name"]

                    # Audit login
                    try:

                        create_audit_log(
                            company_id=user["company_id"],
                            user_id=user["id"],
                            action="User Login",
                            details=(
                                f"User '{user['name']}' "
                                f"logged into the application."
                            )
                        )

                    except Exception:
                        pass

                    return redirect(
                        url_for("dashboard")
                    )

            return "Invalid email or password!"

        except Exception as e:

            return (
                f"Login failed: {str(e)}"
            )

    return render_template(
        "login.html"
    )


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    ai_count = 0
    assessment_count = 0
    risk_count = 0
    document_count = 0

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        # ==================================
        # AI SYSTEM COUNT
        # ==================================

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM ai_systems
            WHERE company_id = %s
            """,
            (company_id,)
        )

        ai_count = cursor.fetchone()[0]

        # ==================================
        # ASSESSMENT COUNT
        # ==================================

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM assessments
            WHERE company_id = %s
            """,
            (company_id,)
        )

        assessment_count = cursor.fetchone()[0]

        # ==================================
        # POTENTIAL RISK COUNT
        # ==================================

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM assessments
            WHERE company_id = %s
            AND (
                employment_related = 1
                OR makes_final_decision = 1
            )
            """,
            (company_id,)
        )

        risk_count = cursor.fetchone()[0]

        cursor.close()
        connection.close()

        # ==================================
        # DOCUMENT COUNT
        # ==================================

        documents_folder = "generated_documents"

        if os.path.exists(
            documents_folder
        ):

            document_count = len(
                [
                    file
                    for file in os.listdir(
                        documents_folder
                    )
                    if file.lower().endswith(".pdf")
                ]
            )

    except Exception:

        pass

    return render_template(
        "dashboard.html",
        user_name=session.get(
            "user_name",
            "User"
        ),
        ai_count=ai_count,
        assessment_count=assessment_count,
        risk_count=risk_count,
        document_count=document_count
    )


# ==========================================
# AI SYSTEMS
# ==========================================

@app.route(
    "/ai-systems",
    methods=["GET", "POST"]
)
def ai_systems():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    # ==================================
    # CREATE AI SYSTEM
    # ==================================

    if request.method == "POST":

        system_name = request.form[
            "system_name"
        ]

        purpose = request.form[
            "purpose"
        ]

        users = request.form[
            "users"
        ]

        data_used = request.form[
            "data_used"
        ]

        deployment_location = request.form[
            "deployment_location"
        ]

        try:

            ai_system_id = create_ai_system(
                company_id,
                system_name,
                purpose,
                users,
                data_used,
                deployment_location
            )

            # Audit log
            try:

                create_audit_log(
                    company_id=company_id,
                    user_id=session["user_id"],
                    action="AI System Created",
                    details=(
                        f"AI system '{system_name}' "
                        f"was created. "
                        f"AI System ID: {ai_system_id}"
                    )
                )

            except Exception:

                pass

            return redirect(
                url_for("ai_systems")
            )

        except Exception as e:

            return (
                f"AI System creation failed: {str(e)}"
            )

    # ==================================
    # GET AI SYSTEMS
    # ==================================

    try:

        systems = get_ai_systems(
            company_id
        )

    except Exception as e:

        return (
            f"Unable to load AI Systems: {str(e)}"
        )

    return render_template(
        "ai_systems.html",
        systems=systems
    )


# ==========================================
# ASSESSMENTS - ALL
# ==========================================

@app.route("/assessments")
def assessments():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT
                a.id AS assessment_id,
                a.ai_system_id,
                a.created_at,
                a.assessment_status,
                s.system_name
            FROM assessments a
            JOIN ai_systems s
                ON a.ai_system_id = s.id
            WHERE a.company_id = %s
            AND s.company_id = %s
            ORDER BY a.id DESC
        """

        cursor.execute(
            query,
            (
                company_id,
                company_id
            )
        )

        assessment_list = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "assessments.html",
            assessments=assessment_list
        )

    except Exception as e:

        return (
            f"Unable to load Assessments: {str(e)}"
        )


# ==========================================
# ASSESSMENT - SINGLE AI SYSTEM
# ==========================================

@app.route(
    "/assessment/<int:ai_system_id>",
    methods=["GET", "POST"]
)
def assessment(ai_system_id):

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    try:

        # ==================================
        # GET AI SYSTEM
        # ==================================

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT *
            FROM ai_systems
            WHERE id = %s
            AND company_id = %s
        """

        cursor.execute(
            query,
            (
                ai_system_id,
                company_id
            )
        )

        ai_system = cursor.fetchone()

        cursor.close()
        connection.close()

        if not ai_system:

            return (
                f"AI system not found or access denied! "
                f"(AI System ID: {ai_system_id}, "
                f"Company ID: {company_id})",
                404
            )

        # ==================================
        # POST - SUBMIT ASSESSMENT
        # ==================================

        if request.method == "POST":

            employment_related = int(
                request.form.get(
                    "employment_related",
                    "0"
                )
            )

            evaluates_people = int(
                request.form.get(
                    "evaluates_people",
                    "0"
                )
            )

            personal_data = int(
                request.form.get(
                    "personal_data",
                    "0"
                )
            )

            eu_related = int(
                request.form.get(
                    "eu_related",
                    "0"
                )
            )

            human_oversight = int(
                request.form.get(
                    "human_oversight",
                    "0"
                )
            )

            makes_final_decision = int(
                request.form.get(
                    "makes_final_decision",
                    "0"
                )
            )

            additional_information = request.form.get(
                "additional_information",
                ""
            )

            # ==================================
            # CREATE ASSESSMENT
            # ==================================

            assessment_id = create_assessment(
                company_id,
                ai_system_id,
                employment_related,
                evaluates_people,
                personal_data,
                eu_related,
                human_oversight,
                makes_final_decision,
                additional_information
            )

            # ==================================
            # RISK
            # ==================================

            risk_level = classify_risk(
                employment_related,
                evaluates_people,
                personal_data,
                eu_related,
                human_oversight,
                makes_final_decision
            )

            # ==================================
            # OBLIGATIONS
            # ==================================

            obligations = get_obligations(
                employment_related,
                evaluates_people,
                personal_data,
                eu_related,
                human_oversight,
                makes_final_decision
            )

            # ==================================
            # CREATE CHECKLIST TASKS
            # ==================================

            for obligation in obligations:

                create_compliance_task(
                    company_id=company_id,
                    ai_system_id=ai_system_id,
                    assessment_id=assessment_id,
                    task_title=obligation["title"],
                    task_description=obligation["description"],
                    priority=obligation["priority"]
                )

            # ==================================
            # AUDIT LOG
            # ==================================

            try:

                create_audit_log(
                    company_id=company_id,
                    user_id=session["user_id"],
                    action="Assessment Submitted",
                    details=(
                        f"Assessment ID: {assessment_id}. "
                        f"AI System: "
                        f"{ai_system['system_name']}. "
                        f"Preliminary Risk: {risk_level}."
                    )
                )

            except Exception:

                pass

            # ==================================
            # AI EXPLANATION
            # ==================================

            ai_explanation = get_compliance_response(

                f"""
AI System: {ai_system["system_name"]}

Preliminary Risk Level: {risk_level}

Potentially Applicable Requirements:

{obligations}

Explain these assessment results in simple language.

Explain why these requirements may be relevant.

Do not make a definitive legal classification.

Recommend human or legal review where appropriate.
"""
            )

            # ==================================
            # RESULT
            # ==================================

            return render_template(
                "result.html",
                assessment_id=assessment_id,
                system_name=ai_system[
                    "system_name"
                ],
                ai_system_id=ai_system_id,
                risk_level=risk_level,
                obligations=obligations,
                ai_explanation=ai_explanation
            )

        # ==================================
        # ASSESSMENT PAGE
        # ==================================

        return render_template(
            "assessment.html",
            system_name=ai_system[
                "system_name"
            ],
            ai_system_id=ai_system_id
        )

    except Exception as e:

        return (
            f"Assessment failed: {str(e)}"
        )


# ==========================================
# REQUIREMENTS
# ==========================================

@app.route("/requirements")
def requirements():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT
                a.id AS assessment_id,
                a.ai_system_id,
                a.employment_related,
                a.evaluates_people,
                a.personal_data,
                a.eu_related,
                a.human_oversight,
                a.makes_final_decision,
                a.created_at,
                s.system_name
            FROM assessments a
            JOIN ai_systems s
                ON a.ai_system_id = s.id
            WHERE a.company_id = %s
            AND s.company_id = %s
            ORDER BY a.id DESC
        """

        cursor.execute(
            query,
            (
                company_id,
                company_id
            )
        )

        assessment_rows = cursor.fetchall()

        cursor.close()
        connection.close()

        requirements_data = []

        for row in assessment_rows:

            obligations = get_obligations(
                row["employment_related"],
                row["evaluates_people"],
                row["personal_data"],
                row["eu_related"],
                row["human_oversight"],
                row["makes_final_decision"]
            )

            for obligation in obligations:

                requirements_data.append(
                    {
                        "assessment_id": row[
                            "assessment_id"
                        ],
                        "ai_system_id": row[
                            "ai_system_id"
                        ],
                        "system_name": row[
                            "system_name"
                        ],
                        "title": obligation[
                            "title"
                        ],
                        "description": obligation[
                            "description"
                        ],
                        "priority": obligation[
                            "priority"
                        ],
                        "created_at": row[
                            "created_at"
                        ]
                    }
                )

        return render_template(
            "requirements.html",
            requirements=requirements_data
        )

    except Exception as e:

        return (
            f"Unable to load Requirements: {str(e)}"
        )


# ==========================================
# CHECKLIST - SINGLE AI SYSTEM
# ==========================================

@app.route(
    "/checklist/<int:ai_system_id>"
)
def checklist(ai_system_id):

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    try:

        # ==================================
        # GET AI SYSTEM
        # ==================================

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT *
            FROM ai_systems
            WHERE id = %s
            AND company_id = %s
        """

        cursor.execute(
            query,
            (
                ai_system_id,
                company_id
            )
        )

        ai_system = cursor.fetchone()

        cursor.close()
        connection.close()

        if not ai_system:

            return (
                "AI system not found or access denied!",
                404
            )

        # ==================================
        # GET LATEST ASSESSMENT
        # ==================================

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT *
            FROM assessments
            WHERE ai_system_id = %s
            AND company_id = %s
            ORDER BY id DESC
            LIMIT 1
        """

        cursor.execute(
            query,
            (
                ai_system_id,
                company_id
            )
        )

        assessment_data = cursor.fetchone()

        cursor.close()
        connection.close()

        if not assessment_data:

            return (
                "No assessment found for this AI system.",
                404
            )

        # ==================================
        # GET OBLIGATIONS
        # ==================================

        obligations = get_obligations(
            assessment_data[
                "employment_related"
            ],
            assessment_data[
                "evaluates_people"
            ],
            assessment_data[
                "personal_data"
            ],
            assessment_data[
                "eu_related"
            ],
            assessment_data[
                "human_oversight"
            ],
            assessment_data[
                "makes_final_decision"
            ]
        )

        return render_template(
            "checklist.html",
            obligations=obligations,
            system_name=ai_system[
                "system_name"
            ],
            ai_system_id=ai_system_id,
            assessment_id=assessment_data["id"]
        )

    except Exception as e:

        return (
            f"Checklist failed: {str(e)}"
        )


# ==========================================
# UPDATE CHECKLIST TASK STATUS
# ==========================================

@app.route(
    "/checklist/update/<int:task_id>",
    methods=["POST"]
)
def update_checklist_status(task_id):

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        # ==================================
        # CHECK TASK OWNERSHIP
        # ==================================

        query = """
            SELECT
                id,
                status
            FROM compliance_tasks
            WHERE id = %s
            AND company_id = %s
        """

        cursor.execute(
            query,
            (
                task_id,
                company_id
            )
        )

        task = cursor.fetchone()

        if not task:

            return (
                "Checklist task not found or access denied!",
                404
            )

        # ==================================
        # TOGGLE STATUS
        # ==================================

        if task["status"] == "Completed":

            new_status = "Pending"

            update_query = """
                UPDATE compliance_tasks
                SET
                    status = %s,
                    completed_at = NULL
                WHERE id = %s
                AND company_id = %s
            """

        else:

            new_status = "Completed"

            update_query = """
                UPDATE compliance_tasks
                SET
                    status = %s,
                    completed_at = NOW()
                WHERE id = %s
                AND company_id = %s
            """

        cursor.execute(
            update_query,
            (
                new_status,
                task_id,
                company_id
            )
        )

        connection.commit()

        # ==================================
        # AUDIT LOG
        # ==================================

        try:

            create_audit_log(
                company_id=company_id,
                user_id=session["user_id"],
                action="Checklist Status Updated",
                details=(
                    f"Task ID {task_id} "
                    f"status changed to {new_status}."
                )
            )

        except Exception:

            pass

        return redirect(
            url_for("checklists")
        )

    except Exception as e:

        if connection:

            connection.rollback()

        return (
            f"Checklist status update failed: {str(e)}"
        )

    finally:

        if cursor:

            cursor.close()

        if connection:

            connection.close()


# ==========================================
# CHECKLISTS - ALL
# ==========================================

@app.route("/checklists")
def checklists():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT
                c.id,
                c.ai_system_id,
                c.assessment_id,
                c.task_title,
                c.task_description,
                c.priority,
                c.status,
                c.completed_at,
                c.created_at,
                s.system_name
            FROM compliance_tasks c
            JOIN ai_systems s
                ON c.ai_system_id = s.id
            WHERE c.company_id = %s
            AND s.company_id = %s
            ORDER BY c.id DESC
        """

        cursor.execute(
            query,
            (
                company_id,
                company_id
            )
        )

        checklist_tasks = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "checklists.html",
            tasks=checklist_tasks
        )

    except Exception as e:

        return (
            f"Unable to load Checklists: {str(e)}"
        )


# ==========================================
# GENERATE PDF DOCUMENT
# ==========================================

@app.route(
    "/generate-document/<int:assessment_id>"
)
def generate_document(assessment_id):

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT
                a.*,
                s.system_name
            FROM assessments a
            JOIN ai_systems s
                ON a.ai_system_id = s.id
            WHERE a.id = %s
            AND a.company_id = %s
            AND s.company_id = %s
        """

        cursor.execute(
            query,
            (
                assessment_id,
                company_id,
                company_id
            )
        )

        assessment_data = cursor.fetchone()

        cursor.close()
        connection.close()

        if not assessment_data:

            return (
                "Assessment not found or access denied!",
                404
            )

        # ==================================
        # RISK
        # ==================================

        risk_level = classify_risk(
            assessment_data[
                "employment_related"
            ],
            assessment_data[
                "evaluates_people"
            ],
            assessment_data[
                "personal_data"
            ],
            assessment_data[
                "eu_related"
            ],
            assessment_data[
                "human_oversight"
            ],
            assessment_data[
                "makes_final_decision"
            ]
        )

        # ==================================
        # OBLIGATIONS
        # ==================================

        obligations = get_obligations(
            assessment_data[
                "employment_related"
            ],
            assessment_data[
                "evaluates_people"
            ],
            assessment_data[
                "personal_data"
            ],
            assessment_data[
                "eu_related"
            ],
            assessment_data[
                "human_oversight"
            ],
            assessment_data[
                "makes_final_decision"
            ]
        )

        # ==================================
        # GENERATE PDF
        # ==================================

        file_path = generate_compliance_pdf(
            assessment_data[
                "system_name"
            ],
            risk_level,
            obligations
        )

        # ==================================
        # AUDIT LOG
        # ==================================

        try:

            create_audit_log(
                company_id=company_id,
                user_id=session["user_id"],
                action="Compliance Document Generated",
                details=(
                    f"PDF generated for "
                    f"assessment ID {assessment_id}. "
                    f"AI System: "
                    f"{assessment_data['system_name']}."
                )
            )

        except Exception:

            pass

        return send_file(
            file_path,
            as_attachment=True
        )

    except Exception as e:

        return (
            f"Document generation failed: {str(e)}"
        )


# ==========================================
# DOCUMENTS
# ==========================================

@app.route("/documents")
def documents():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT
                a.id AS assessment_id,
                a.ai_system_id,
                a.created_at,
                s.system_name
            FROM assessments a
            JOIN ai_systems s
                ON a.ai_system_id = s.id
            WHERE a.company_id = %s
            AND s.company_id = %s
            ORDER BY a.id DESC
        """

        cursor.execute(
            query,
            (
                company_id,
                company_id
            )
        )

        assessment_rows = cursor.fetchall()

        cursor.close()
        connection.close()

        documents_list = []

        for row in assessment_rows:

            file_name = (
                f"{row['system_name'].replace(' ', '_')}"
                f"_compliance_report.pdf"
            )

            file_path = os.path.join(
                "generated_documents",
                file_name
            )

            documents_list.append(
                {
                    "assessment_id": row[
                        "assessment_id"
                    ],
                    "ai_system_id": row[
                        "ai_system_id"
                    ],
                    "system_name": row[
                        "system_name"
                    ],
                    "file_name": file_name,
                    "created_at": row[
                        "created_at"
                    ],
                    "exists": os.path.exists(
                        file_path
                    )
                }
            )

        return render_template(
            "documents.html",
            documents=documents_list
        )

    except Exception as e:

        return (
            f"Unable to load Documents: {str(e)}"
        )


# ==========================================
# AI COMPLIANCE AGENT
# ==========================================

@app.route(
    "/agent",
    methods=["GET", "POST"]
)
def agent():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    response = None

    if request.method == "POST":

        question = request.form.get(
            "question",
            ""
        )

        if question.strip():

            try:

                response = get_compliance_response(
                    question
                )

            except Exception as e:

                response = (
                    f"AI Agent Error: {str(e)}"
                )

    return render_template(
        "agent.html",
        response=response
    )


# ==========================================
# EVIDENCE
# ==========================================

@app.route(
    "/evidence",
    methods=["GET", "POST"]
)
def evidence():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]
    user_id = session["user_id"]

    try:

        # ==================================
        # POST - UPLOAD EVIDENCE
        # ==================================

        if request.method == "POST":

            evidence_name = request.form.get(
                "evidence_name",
                ""
            ).strip()

            description = request.form.get(
                "description",
                ""
            ).strip()

            ai_system_id = request.form.get(
                "ai_system_id",
                ""
            ).strip()

            evidence_file = request.files.get(
                "evidence_file"
            )

            if not evidence_name:

                return (
                    "Evidence title is required!"
                )

            if not ai_system_id:

                return (
                    "AI System ID is required!"
                )

            try:

                ai_system_id = int(
                    ai_system_id
                )

            except ValueError:

                return (
                    "Invalid AI System ID!"
                )

            # ==================================
            # CHECK AI SYSTEM
            # ==================================

            connection = get_db_connection()

            cursor = connection.cursor(
                dictionary=True
            )

            cursor.execute(
                """
                SELECT
                    id,
                    system_name
                FROM ai_systems
                WHERE id = %s
                AND company_id = %s
                """,
                (
                    ai_system_id,
                    company_id
                )
            )

            ai_system = cursor.fetchone()

            cursor.close()
            connection.close()

            if not ai_system:

                return (
                    "AI system not found or access denied!",
                    404
                )

            # ==================================
            # SAVE FILE
            # ==================================

            saved_file_name = None

            if (
                evidence_file
                and evidence_file.filename
            ):

                original_name = secure_filename(
                    evidence_file.filename
                )

                if not original_name:

                    return (
                        "Invalid file name!"
                    )

                extension = os.path.splitext(
                    original_name
                )[1].lower()

                allowed_extensions = {
                    ".pdf",
                    ".doc",
                    ".docx",
                    ".txt",
                    ".csv",
                    ".xlsx",
                    ".xls",
                    ".png",
                    ".jpg",
                    ".jpeg"
                }

                if extension not in allowed_extensions:

                    return (
                        "Unsupported file type!"
                    )

                os.makedirs(
                    "uploads",
                    exist_ok=True
                )

                saved_file_name = (
                    f"{uuid4().hex}_"
                    f"{original_name}"
                )

                file_path = os.path.join(
                    "uploads",
                    saved_file_name
                )

                evidence_file.save(
                    file_path
                )

            # ==================================
            # SAVE DATABASE RECORD
            # ==================================

            evidence_id = create_evidence(
                company_id=company_id,
                ai_system_id=ai_system_id,
                evidence_name=evidence_name,
                description=description,
                file_name=saved_file_name
            )

            # ==================================
            # AUDIT LOG
            # ==================================

            try:

                create_audit_log(
                    company_id=company_id,
                    user_id=user_id,
                    action="Evidence Uploaded",
                    details=(
                        f"Evidence '{evidence_name}' "
                        f"added for AI system "
                        f"'{ai_system['system_name']}'. "
                        f"Evidence ID: {evidence_id}."
                    )
                )

            except Exception:

                pass

            return redirect(
                url_for("evidence")
            )

        # ==================================
        # GET - EVIDENCE LIST
        # ==================================

        evidence_list = get_evidence(
            company_id
        )

        return render_template(
            "evidence.html",
            user_name=session.get(
                "user_name",
                "User"
            ),
            evidence_list=evidence_list
        )

    except Exception as e:

        return (
            f"Evidence operation failed: {str(e)}"
        )


# ==========================================
# MONITORING
# ==========================================

@app.route("/monitoring")
def monitoring():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    try:

        monitoring_records = (
            get_monitoring_records(
                company_id
            )
        )

        return render_template(
            "monitoring.html",
            user_name=session.get(
                "user_name",
                "User"
            ),
            monitoring_records=monitoring_records
        )

    except Exception as e:

        return (
            f"Monitoring operation failed: {str(e)}"
        )


# ==========================================
# AUDIT TRAIL
# ==========================================

@app.route("/audit-trail")
def audit_trail():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    company_id = session["company_id"]

    try:

        audit_logs = get_audit_logs(
            company_id
        )

        return render_template(
            "audit_trail.html",
            user_name=session.get(
                "user_name",
                "User"
            ),
            audit_logs=audit_logs
        )

    except Exception as e:

        return (
            f"Audit Trail operation failed: {str(e)}"
        )


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    if "user_id" in session:

        try:

            create_audit_log(
                company_id=session.get(
                    "company_id"
                ),
                user_id=session.get(
                    "user_id"
                ),
                action="User Logout",
                details=(
                    f"User '"
                    f"{session.get('user_name', 'User')}' "
                    f"logged out."
                )
            )

        except Exception:

            pass

    session.clear()

    return redirect(
        url_for("login")
    )


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )