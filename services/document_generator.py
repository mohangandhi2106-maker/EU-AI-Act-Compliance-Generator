from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import os


def generate_compliance_pdf(
    system_name,
    risk_level,
    obligations
):

    # Create reports folder

    reports_folder = "reports"

    if not os.path.exists(reports_folder):

        os.makedirs(reports_folder)


    # File name

    safe_name = system_name.replace(" ", "_")

    file_path = os.path.join(
        reports_folder,
        f"{safe_name}_Compliance_Report.pdf"
    )


    # Create PDF

    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )


    # Styles

    styles = getSampleStyleSheet()

    title_style = styles["Title"]

    heading_style = styles["Heading2"]

    normal_style = styles["BodyText"]


    # PDF Content

    elements = []


    # Title

    elements.append(
        Paragraph(
            "EU AI Act Compliance Report",
            title_style
        )
    )

    elements.append(
        Spacer(1, 0.3 * inch)
    )


    # AI System Name

    elements.append(
        Paragraph(
            f"<b>AI System:</b> {system_name}",
            normal_style
        )
    )

    elements.append(
        Spacer(1, 0.2 * inch)
    )


    # Risk Level

    elements.append(
        Paragraph(
            f"<b>Risk Level:</b> {risk_level}",
            normal_style
        )
    )

    elements.append(
        Spacer(1, 0.3 * inch)
    )


    # Requirements Heading

    elements.append(
        Paragraph(
            "Potentially Applicable Requirements",
            heading_style
        )
    )

    elements.append(
        Spacer(1, 0.2 * inch)
    )


    # Obligations

    obligation_list = []


    for obligation in obligations:

        # If obligation is dictionary

        if isinstance(obligation, dict):

            title = obligation.get(
                "title",
                "Requirement"
            )

            description = obligation.get(
                "description",
                ""
            )

            text = (
                f"<b>{title}</b><br/>"
                f"{description}"
            )

        else:

            text = str(obligation)


        obligation_list.append(

            ListItem(
                Paragraph(
                    text,
                    normal_style
                )
            )

        )


    if obligation_list:

        elements.append(

            ListFlowable(
                obligation_list,
                bulletType="bullet"
            )

        )

    else:

        elements.append(

            Paragraph(
                "No specific requirements were identified.",
                normal_style
            )

        )


    elements.append(
        Spacer(1, 0.4 * inch)
    )


    # Disclaimer

    elements.append(

        Paragraph(
            "<b>Disclaimer:</b> "
            "This report provides a preliminary compliance "
            "assessment and does not constitute legal advice. "
            "Human and legal review is recommended.",
            normal_style
        )

    )


    # Generate PDF

    document.build(elements)


    return file_path