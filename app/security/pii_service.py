
import re

from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine


class PIIService:

    def __init__(self):
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()

        # Egyptian mobile numbers
        self.egyptian_phone_pattern = re.compile(
            r"(?<!\d)(?:\+20|0020|0)?"
            r"(?:10|11|12|15)"
            r"(?:[\s-]?\d){8}(?!\d)"
        )

        # Normalize Arabic and Persian digits
        self.digit_translation = str.maketrans(
            "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹",
            "01234567890123456789"
        )

        # Arabic name with explicit context
        self.arabic_name_pattern = re.compile(
            r"(?:اسمي|انا|أنا|اسم العميل|الاسم)"
            r"\s*[:：]?\s*"
            r"([\u0621-\u064A\u066E-\u06D3]+"
            r"(?:\s+[\u0621-\u064A\u066E-\u06D3]+){1,3})"
        )

        # Arabic characters
        self.arabic_chars_pattern = re.compile(
            r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]"
        )

    def _find_arabic_pii(self, text: str) -> list:
        findings = []

        # Normalize Arabic and Persian digits
        normalized_text = text.translate(self.digit_translation)

        # Detect Egyptian phone numbers
        for match in self.egyptian_phone_pattern.finditer(
            normalized_text
        ):
            findings.append({
                "start": match.start(),
                "end": match.end(),
                "entity_type": "PHONE_NUMBER",
                "score": 0.95
            })

        # Detect Arabic names in explicit contexts
        for match in self.arabic_name_pattern.finditer(text):
            name_start, name_end = match.span(1)

            findings.append({
                "start": name_start,
                "end": name_end,
                "entity_type": "PERSON",
                "score": 0.90
            })

        return findings

    def _find_presidio_pii(self, text: str) -> list:
        # Replace Arabic characters with spaces
        analysis_text = self.arabic_chars_pattern.sub(" ", text)

        results = self.analyzer.analyze(
            text=analysis_text,
            language="en",
            entities=[
                "PERSON",
                "EMAIL_ADDRESS",
                "PHONE_NUMBER",
                "IP_ADDRESS"
            ],
            score_threshold=0.70
        )

        return [
            {
                "start": result.start,
                "end": result.end,
                "entity_type": result.entity_type,
                "score": round(result.score, 2)
            }
            for result in results
        ]

    def _remove_overlaps(self, findings: list) -> list:
        # Prefer the highest-confidence finding
        findings = sorted(
            findings,
            key=lambda item: (
                item["start"],
                -item["score"],
                -(item["end"] - item["start"])
            )
        )

        selected = []

        for finding in findings:
            overlaps = any(
                finding["start"] < existing["end"]
                and finding["end"] > existing["start"]
                for existing in selected
            )

            if not overlaps:
                selected.append(finding)

        return selected

    def detect_and_redact(self, text: str) -> dict:

        if not isinstance(text, str):
            raise TypeError("Input text must be a string")

        if not text.strip():
            return {
                "redacted_text": text,
                "detected_entities": []
            }

        findings = []

        findings.extend(self._find_arabic_pii(text))
        findings.extend(self._find_presidio_pii(text))

        findings = self._remove_overlaps(findings)

        # Redact from right to left
        redacted_text = text

        for finding in sorted(
            findings,
            key=lambda item: item["start"],
            reverse=True
        ):
            start = finding["start"]
            end = finding["end"]
            entity_type = finding["entity_type"]

            redacted_text = (
                redacted_text[:start]
                + f"<{entity_type}>"
                + redacted_text[end:]
            )

        detected_entities = [
            {
                "entity_type": finding["entity_type"],
                "score": finding["score"]
            }
            for finding in findings
        ]

        return {
            "redacted_text": redacted_text,
            "detected_entities": detected_entities
        }
