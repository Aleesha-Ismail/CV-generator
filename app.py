import gradio as gr
import transformers

from config import (
    DEFAULT_EKP,
    DEFAULT_JOB_TITLE,
    DEFAULT_START_DATE,
    DEFAULT_SVS,
    GRADIO_DEBUG,
    GRADIO_SERVER_NAME,
    GRADIO_SERVER_PORT,
    GRADIO_SHARE,
)
from models import extract_candidate_data, get_cv_processor
from utils import (
    cleanup_old_outputs,
    create_german_cv_docx,
    format_profile_text,
    generate_unique_filename,
    read_pdf_content,
)

# Configure transformers logging
transformers.logging.set_verbosity_error()


def _file_path(value) -> str:
    """Gradio returns a file wrapper with a .name attribute."""
    return value.name if hasattr(value, "name") else value


def extract_text_from_pdf(pdf_file) -> str:
    """Extract text from an uploaded PDF file."""
    return read_pdf_content(_file_path(pdf_file))


def generate_profile_from_text(
    cv_text: str,
    references: str = "",
    certificates: str = "",
) -> dict:
    """Generate a comprehensive profile from CV text, references, and certificates."""
    extracted_data = extract_candidate_data(cv_text)

    # Add default values if not found
    if not extracted_data.get("job_title"):
        extracted_data["job_title"] = DEFAULT_JOB_TITLE
    if not extracted_data.get("einkaufskurzprofil"):
        extracted_data["einkaufskurzprofil"] = DEFAULT_EKP
    if not extracted_data.get("stundenverrechnungssatz"):
        extracted_data["stundenverrechnungssatz"] = DEFAULT_SVS
    if not extracted_data.get("starttermin"):
        extracted_data["starttermin"] = DEFAULT_START_DATE

    # Add references and certificates if provided
    if references:
        extracted_data["referenzen"] = references
    if certificates:
        extracted_data["zertifikate"] = certificates

    remarks = extracted_data.get("zusaetzliche_bemerkungen", "")
    if references or certificates:
        remarks += "\n\nZusätzliche Informationen:\n"
        if references:
            remarks += f"- Referenzen: {references}\n"
        if certificates:
            remarks += f"- Zertifikate: {certificates}\n"

    extracted_data["zusaetzliche_bemerkungen"] = remarks

    return extracted_data


def create_docx_profile(profile_data: dict) -> str:
    """Create a uniquely named DOCX file so concurrent requests cannot collide."""
    cleanup_old_outputs()
    filename = generate_unique_filename("Bewerberprofil", "docx")
    return create_german_cv_docx(profile_data, filename)


def handle_inputs(text_input: str, pdf_file, references: str, certificates: str):
    """Handle both text and PDF inputs and generate a profile."""
    if pdf_file:
        text_input = extract_text_from_pdf(pdf_file)

    if not text_input or not text_input.strip():
        return "⚠️ Kein Text gefunden im Lebenslauf.", None

    profile_data = generate_profile_from_text(text_input, references, certificates)
    formatted_text = format_profile_text(profile_data)
    docx_path = create_docx_profile(profile_data)

    return formatted_text, docx_path


def create_interface():
    with gr.Blocks(title="Kandidatenprofil Generator", css="""
        #title {
            text-align: center;
            margin-top: 10px;
        }
    """) as demo:
        gr.Markdown(
            "## 👥 **Automatisches Kandidatenprofil**<br>"
            "powered by KI — Für Personalberater",
            elem_id="title",
        )
        gr.Markdown(
            "> **Datenschutz:** Lebensläufe enthalten personenbezogene Daten. "
            "Der öffentliche Gradio-Tunnel ist standardmäßig deaktiviert."
        )

        with gr.Row():
            with gr.Column():
                input_text = gr.Textbox(
                    label="Part 1 📄 Lebenslauftext (oder leer lassen und PDF hochladen)",
                    lines=10,
                    placeholder="Optional",
                )
                pdf_input = gr.File(
                    label="Part 2 📎 Lebenslauf als PDF hochladen",
                    file_types=[".pdf"],
                )
                references_input = gr.Textbox(
                    label="Part 3 🗣️ Referenzen / Aussagen",
                    lines=5,
                    placeholder="Optional",
                )
                certificates_input = gr.Textbox(
                    label="Part 4 🎓 Zertifikate & Schulungen",
                    lines=5,
                    placeholder="Optional",
                )
                generate_btn = gr.Button("🔍 Profil generieren")

            with gr.Column():
                output_text = gr.Textbox(
                    label="Part 5 📌 Generiertes Profil",
                    lines=20,
                )
                file_output = gr.File(
                    label="Part 6 ⬇️ Herunterladen: Word-Datei",
                    file_types=[".docx"],
                )

        generate_btn.click(
            fn=handle_inputs,
            inputs=[input_text, pdf_input, references_input, certificates_input],
            outputs=[output_text, file_output],
        )

    return demo


if __name__ == "__main__":
    get_cv_processor()

    demo = create_interface()
    demo.queue()
    demo.launch(
        share=GRADIO_SHARE,
        server_name=GRADIO_SERVER_NAME,
        server_port=GRADIO_SERVER_PORT,
        debug=GRADIO_DEBUG,
    )
