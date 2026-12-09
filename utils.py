import os
import time
from datetime import datetime
from typing import Dict

import fitz  # PyMuPDF
from docx import Document


def create_output_directory(directory: str = "output") -> None:
    """Create output directory if it doesn't exist."""
    os.makedirs(directory, exist_ok=True)


def generate_unique_filename(base_name: str, extension: str) -> str:
    """Generate a unique filename so concurrent requests cannot overwrite each other."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    return f"{base_name}_{timestamp}.{extension}"


def cleanup_old_outputs(directory: str = "output", max_age_seconds: int = 3600) -> None:
    """Delete generated DOCX files older than max_age_seconds."""
    if not os.path.isdir(directory):
        return

    now = time.time()
    for name in os.listdir(directory):
        if not name.endswith(".docx"):
            continue
        path = os.path.join(directory, name)
        try:
            if now - os.path.getmtime(path) > max_age_seconds:
                os.remove(path)
        except OSError:
            pass


def format_profile_text(profile_data: Dict) -> str:
    """Format profile data into readable text according to the German template."""
    lines = []

    # Header section
    lines.append("**Titel des Job Postings**")
    lines.append("")
    lines.append("| | **angefragt** | **falls abweichend** |")
    lines.append("|---|---|---|")
    lines.append(f"| **Einkaufskurzprofil (EKP)** | | {profile_data.get('einkaufskurzprofil', '')} |")
    lines.append(
        f"| **Stundenverrechnungssatz (SVS)** | "
        f"**{profile_data.get('stundenverrechnungssatz', '€')}** | **€** |"
    )
    lines.append(f"| **Möglicher Starttermin** | {profile_data.get('starttermin', '')} | |")
    lines.append("")

    # Personal data
    name = " ".join(
        part for part in [profile_data.get("vorname", ""), profile_data.get("nachname", "")] if part
    )
    if name or profile_data.get("email") or profile_data.get("phone"):
        lines.append("**Persönliche Daten**")
        lines.append("")
        if name:
            lines.append(f"Name: {name}")
        if profile_data.get("email"):
            lines.append(f"E-Mail: {profile_data['email']}")
        if profile_data.get("phone"):
            lines.append(f"Telefon: {profile_data['phone']}")
        lines.append("")

    # Professional Experience
    lines.append("**Berufserfahrung:**")
    lines.append("")
    for exp in profile_data.get("berufserfahrung", []):
        lines.append(f"**{exp.get('period', '')}** | {exp.get('company', '')}")
        lines.append(f"{exp.get('description', '')}")
        lines.append("")

    # Education
    lines.append("**Ausbildung:**")
    lines.append("")
    for edu in profile_data.get("ausbildung", []):
        lines.append(f"**{edu.get('period', '')}** | {edu.get('institution', '')}")
        lines.append(f"{edu.get('description', '')}")
        lines.append("")

    # Skills
    lines.append("**Kompetenzen:**")
    lines.append("")
    lines.append("EDV-Kenntnisse:")
    lines.append("")
    for skill in profile_data.get("edv_kenntnisse", []):
        lines.append(f"| {skill}: | Advanced |")
    lines.append("")

    lines.append("Sonstige Techniken:")
    lines.append("")
    for skill in profile_data.get("sonstige_techniken", []):
        lines.append(f"| {skill}: | Advanced |")
    lines.append("")

    lines.append("Sprachkenntnisse:")
    lines.append("")
    for language in profile_data.get("sprachkenntnisse", []):
        lines.append(f"| {language}: | Advanced |")
    lines.append("")

    # Additional remarks
    lines.append("**Zusätzliche Bemerkungen**")
    lines.append("")
    lines.append(profile_data.get("zusaetzliche_bemerkungen", ""))

    return "\n".join(lines)


def create_german_cv_docx(
    profile_data: Dict,
    filename: str,
    output_dir: str = "output",
) -> str:
    """Create a DOCX file matching the German CV template format."""
    create_output_directory(output_dir)
    filepath = os.path.join(output_dir, filename)

    doc = Document()

    # Header table: job title, EKP, SVS
    table = doc.add_table(rows=4, cols=3)
    table.style = "Table Grid"

    header_cells = table.rows[0].cells
    header_cells[0].text = "Titel des Job Postings"
    header_cells[1].text = profile_data.get("job_title", "")
    header_cells[2].text = ""

    sub_cells = table.rows[1].cells
    sub_cells[0].text = ""
    sub_cells[1].text = "angefragt"
    sub_cells[2].text = "falls abweichend"

    ekp_cells = table.rows[2].cells
    ekp_cells[0].text = "Einkaufskurzprofil (EKP)"
    ekp_cells[1].text = ""
    ekp_cells[2].text = profile_data.get("einkaufskurzprofil", "X|YYY|XXX|Z")

    svs_cells = table.rows[3].cells
    svs_cells[0].text = "Stundenverrechnungssatz (SVS)"
    svs_cells[1].text = profile_data.get("stundenverrechnungssatz", "€")
    svs_cells[2].text = "€"

    doc.add_paragraph()

    start_table = doc.add_table(rows=1, cols=3)
    start_table.style = "Table Grid"
    start_cells = start_table.rows[0].cells
    start_cells[0].text = "Möglicher Starttermin (verfügbar ab / Kündigungsfrist)"
    start_cells[1].text = profile_data.get("starttermin", "01.04.2025")
    start_cells[2].text = ""

    doc.add_paragraph()

    # Personal data
    doc.add_heading("Persönliche Daten des Zeitarbeitnehmers", level=2)

    personal_fields = [
        ("Anrede", profile_data.get("anrede", "")),
        ("Vorname", profile_data.get("vorname", "")),
        ("Nachname", profile_data.get("nachname", "")),
        ("Geburtsdatum", profile_data.get("geburtsdatum", "")),
        ("Geburtsort", profile_data.get("geburtsort", "")),
        ("Staatsangehörigkeit", profile_data.get("staatsangehoerigkeit", "")),
        ("E-Mail", profile_data.get("email", "")),
        ("Telefon", profile_data.get("phone", "")),
    ]

    personal_table = doc.add_table(rows=len(personal_fields), cols=2)
    personal_table.style = "Table Grid"
    for row, (label, value) in zip(personal_table.rows, personal_fields):
        row.cells[0].text = label
        row.cells[1].text = value

    doc.add_paragraph()

    # Work experience
    doc.add_heading("Berufserfahrung:", level=2)
    for exp in profile_data.get("berufserfahrung", []):
        exp_table = doc.add_table(rows=1, cols=2)
        exp_table.style = "Table Grid"
        exp_table.cell(0, 0).text = exp.get("period", "")
        exp_table.cell(0, 1).text = f"{exp.get('company', '')}\n\n{exp.get('description', '')}"
        doc.add_paragraph()

    # Education
    doc.add_heading("Ausbildung:", level=2)
    for edu in profile_data.get("ausbildung", []):
        edu_table = doc.add_table(rows=1, cols=2)
        edu_table.style = "Table Grid"
        edu_table.cell(0, 0).text = edu.get("period", "")
        edu_table.cell(0, 1).text = f"{edu.get('institution', '')}\n\n{edu.get('description', '')}"
        doc.add_paragraph()

    # Skills
    doc.add_heading("Kompetenzen:", level=2)

    def add_skill_rows(title: str, values) -> None:
        doc.add_paragraph(title)
        for value in values:
            skill_table = doc.add_table(rows=1, cols=2)
            skill_table.style = "Table Grid"
            skill_table.cell(0, 0).text = f"{value}:"
            skill_table.cell(0, 1).text = "Advanced"

    add_skill_rows("EDV-Kenntnisse:", profile_data.get("edv_kenntnisse", []))
    doc.add_paragraph()
    add_skill_rows("Sonstige Techniken:", profile_data.get("sonstige_techniken", []))
    doc.add_paragraph()
    add_skill_rows("Sprachkenntnisse:", profile_data.get("sprachkenntnisse", []))
    doc.add_paragraph()

    # Additional remarks
    doc.add_heading("Zusätzliche Bemerkungen", level=2)
    remarks_table = doc.add_table(rows=1, cols=1)
    remarks_table.style = "Table Grid"
    remarks_table.cell(0, 0).text = profile_data.get("zusaetzliche_bemerkungen", "")

    doc.save(filepath)
    return filepath


def read_pdf_content(pdf_path: str) -> str:
    """Read content from a PDF file."""
    try:
        with fitz.open(pdf_path) as doc:
            return "".join(page.get_text() for page in doc)
    except Exception as exc:
        print(f"Error reading PDF: {exc}")
        return ""
