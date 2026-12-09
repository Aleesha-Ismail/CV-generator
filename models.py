from datetime import datetime
import re
from typing import Dict, List

import torch
import transformers
from transformers import pipeline

from config import (
    EDV_SKILLS,
    LANGUAGES,
    NER_MODEL,
    SUMMARY_MAX_INPUT_CHARS,
    SUMMARY_MAX_LENGTH,
    SUMMARY_MIN_LENGTH,
    SUMMARIZATION_MODEL,
    TECHNICAL_SKILLS,
)
from parsing import extract_contact_info, guess_name, split_name

# Configure transformers logging
transformers.logging.set_verbosity_error()


class CVProcessor:
    """Process CV text with transformer models and lightweight heuristics."""

    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.ner_pipeline = None
        self.summarizer = None
        self._load_models()

    def _load_models(self):
        """Load the NER and summarization pipelines."""
        print("Loading models...")
        try:
            self.ner_pipeline = pipeline(
                "ner",
                model=NER_MODEL,
                aggregation_strategy="simple",
                device=0 if self.device == "cuda" else -1,
            )
            self.summarizer = pipeline(
                "summarization",
                model=SUMMARIZATION_MODEL,
                device=0 if self.device == "cuda" else -1,
            )
            print(f"Models loaded successfully on {self.device}")
        except Exception as exc:
            print(f"Error loading models: {exc}")
            raise

    def extract_entities(self, text: str) -> List[Dict]:
        """Extract named entities from text."""
        if not self.ner_pipeline:
            raise ValueError("NER pipeline not loaded")

        try:
            return self.ner_pipeline(text)
        except Exception as exc:
            print(f"Error in entity extraction: {exc}")
            return []

    def summarize_text(self, text: str) -> str:
        """Summarize the input text."""
        if not self.summarizer:
            raise ValueError("Summarizer pipeline not loaded")

        try:
            if len(text) > SUMMARY_MAX_INPUT_CHARS:
                text = text[:SUMMARY_MAX_INPUT_CHARS]

            summary = self.summarizer(
                text,
                max_length=SUMMARY_MAX_LENGTH,
                min_length=SUMMARY_MIN_LENGTH,
                do_sample=False,
                truncation=True,
            )
            return summary[0]["summary_text"]
        except Exception as exc:
            print(f"Error in text summarization: {exc}")
            return "Zusammenfassung konnte nicht erstellt werden."

    def extract_work_experience(self, text: str) -> List[Dict]:
        """Extract work experience entries from text."""
        experiences = []

        date_pattern = r"(\d{1,2}\/\d{4}|\d{4})\s*[-–]\s*(\d{1,2}\/\d{4}|\d{4}|dato|heute)"
        company_pattern = r"([A-ZÄÖÜÄ][a-zäöüß\s&,.-]+(?:AG|GmbH|KG|e\.V\.|Inc\.|Ltd\.|Co\.))"

        sections = re.split(r"\n\s*\n", text)

        for section in sections:
            if any(
                keyword in section.lower()
                for keyword in ["erfahrung", "tätigkeit", "position", "stelle"]
            ):
                dates = re.findall(date_pattern, section)
                companies = re.findall(company_pattern, section)

                if dates and companies:
                    experiences.append(
                        {
                            "period": f"{dates[0][0]} - {dates[0][1]}",
                            "company": companies[0],
                            "description": section.strip(),
                        }
                    )

        return experiences

    def extract_education(self, text: str) -> List[Dict]:
        """Extract education entries from text."""
        education = []

        education_keywords = [
            "ausbildung", "studium", "weiterbildung", "abschluss",
            "universität", "hochschule", "schule",
        ]
        date_pattern = r"(\d{4})\s*[-–]\s*(\d{4}|dato|heute)"

        sections = re.split(r"\n\s*\n", text)

        for section in sections:
            if any(keyword in section.lower() for keyword in education_keywords):
                dates = re.findall(date_pattern, section)
                education.append(
                    {
                        "period": f"{dates[0][0]} - {dates[0][1]}" if dates else "",
                        "institution": "",
                        "degree": "",
                        "description": section.strip(),
                    }
                )

        return education

    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract skills categorized by type."""
        skills = {
            "edv_kenntnisse": [],
            "sonstige_techniken": [],
            "sprachkenntnisse": [],
        }

        text_lower = text.lower()

        def collect(candidates: List[str], target: List[str]) -> None:
            for candidate in candidates:
                if candidate.lower() in text_lower and candidate not in target:
                    target.append(candidate)

        collect(EDV_SKILLS, skills["edv_kenntnisse"])
        collect(TECHNICAL_SKILLS, skills["sonstige_techniken"])
        collect(LANGUAGES, skills["sprachkenntnisse"])

        return skills

    def _extract_name(self, raw_text: str, ner_results: List[Dict]) -> str:
        """Use NER first, then fall back to a first-line heuristic."""
        for entity in ner_results:
            group = entity.get("entity_group") or entity.get("entity", "")
            if str(group).upper() in {"PER", "PERSON", "B-PER", "I-PER"}:
                word = entity.get("word", "").replace("##", "").strip()
                if word:
                    return word
        return guess_name(raw_text)

    def extract_candidate_data(self, raw_text: str) -> Dict:
        """Extract structured data from raw input text according to the German template."""
        if not raw_text or not raw_text.strip():
            return self._get_empty_template()

        contacts = extract_contact_info(raw_text)
        ner_results = self.extract_entities(raw_text)
        name = self._extract_name(raw_text, ner_results)
        vorname, nachname = split_name(name)

        work_experience = self.extract_work_experience(raw_text)
        education = self.extract_education(raw_text)
        skills = self.extract_skills(raw_text)
        summary = self.summarize_text(raw_text)

        return {
            # Header information
            "job_title": "SAP Meister/Techniker",
            "einkaufskurzprofil": "X|YYY|XXX|Z",
            "stundenverrechnungssatz": "€",
            "starttermin": "01.04.2025",
            # Personal information
            "name": name,
            "vorname": vorname,
            "nachname": nachname,
            "email": contacts["email"],
            "phone": contacts["phone"],
            # Professional experience
            "berufserfahrung": work_experience,
            # Education
            "ausbildung": education,
            # Skills
            "edv_kenntnisse": skills["edv_kenntnisse"],
            "sonstige_techniken": skills["sonstige_techniken"],
            "sprachkenntnisse": skills["sprachkenntnisse"],
            # Summary
            "summary": summary,
            "zusaetzliche_bemerkungen": (
                f"Profil automatisch generiert am {datetime.now().strftime('%d.%m.%Y')}"
            ),
        }

    def _get_empty_template(self) -> Dict:
        """Return empty template structure."""
        return {
            "job_title": "",
            "einkaufskurzprofil": "",
            "stundenverrechnungssatz": "€",
            "starttermin": "",
            "name": "",
            "vorname": "",
            "nachname": "",
            "email": "",
            "phone": "",
            "berufserfahrung": [],
            "ausbildung": [],
            "edv_kenntnisse": [],
            "sonstige_techniken": [],
            "sprachkenntnisse": [],
            "summary": "",
            "zusaetzliche_bemerkungen": "",
        }


# Global instance
cv_processor = None


def get_cv_processor() -> CVProcessor:
    """Get or create the global CV processor instance."""
    global cv_processor
    if cv_processor is None:
        cv_processor = CVProcessor()
    return cv_processor


def extract_candidate_data(raw_text: str) -> Dict:
    """Convenience function to extract candidate data."""
    processor = get_cv_processor()
    return processor.extract_candidate_data(raw_text)
