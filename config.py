import os

# Model configurations.
# NER_MODEL must be a token-classification model. Override with the NER_MODEL
# environment variable to use a German or multilingual model, for example:
#   NER_MODEL=Davlan/bert-base-multilingual-cased-ner-hrl
NER_MODEL = os.getenv("NER_MODEL", "dslim/bert-base-NER")
SUMMARIZATION_MODEL = os.getenv("SUMMARIZATION_MODEL", "sshleifer/distilbart-cnn-12-6")

# Output configurations
OUTPUT_DIR = "output"

# Processing configurations
SUMMARY_MAX_LENGTH = 150
SUMMARY_MIN_LENGTH = 40
SUMMARY_MAX_INPUT_CHARS = 4000

# File type configurations
ALLOWED_PDF_EXTENSIONS = [".pdf"]
ALLOWED_DOCX_EXTENSIONS = [".docx"]

# Gradio configurations
# Keep share=False: uploaded CVs contain personal data and must not be exposed
# through a public tunnel by default.
GRADIO_SHARE = os.getenv("GRADIO_SHARE", "false").lower() in {"1", "true", "yes"}
GRADIO_SERVER_NAME = os.getenv("GRADIO_SERVER_NAME", "127.0.0.1")
GRADIO_SERVER_PORT = int(os.getenv("GRADIO_SERVER_PORT", "7860"))
GRADIO_DEBUG = False

# German CV specific configurations
DEFAULT_JOB_TITLE = "SAP Meister/Techniker"
DEFAULT_EKP = "X|YYY|XXX|Z"
DEFAULT_SVS = "€"
DEFAULT_START_DATE = "01.04.2025"

# Skills categories for German format
EDV_SKILLS = [
    "MS-Word", "MS-Excel", "MS-Outlook", "SAP", "Python", "Java",
    "JavaScript", "SQL", "HTML", "CSS", "PowerPoint", "Access",
]

TECHNICAL_SKILLS = [
    "Schienenfahrzeugbau", "Dokumentation", "Koordination",
    "Projektmanagement", "Qualitätssicherung", "Mechanik",
    "Hydraulik", "Pneumatik", "Elektrik",
]

LANGUAGES = [
    "Deutsch", "Englisch", "Französisch", "Spanisch", "Italienisch",
]
