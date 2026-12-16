"""PII redaction: regex for emails/phones, then Microsoft Presidio.

Known limitation: name detection uses an English spaCy model, so names in
other languages may be missed. Pattern rules (NHS numbers, postcodes) work
in any language.
"""
from functools import lru_cache

from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

from pipeline.guardrails import redact_obvious_pii

PLACEHOLDERS = {
    "PERSON": "[REDACTED NAME]",
    "LOCATION": "[REDACTED LOCATION]",
    "NHS_NUMBER": "[REDACTED NHS NUMBER]",
    "UK_POSTCODE": "[REDACTED POSTCODE]",
}


@lru_cache(maxsize=1)
def _analyzer() -> AnalyzerEngine:
    analyzer = AnalyzerEngine()  # loads spaCy once; slow first time
    analyzer.registry.add_recognizer(PatternRecognizer(
        supported_entity="NHS_NUMBER",
        patterns=[Pattern("nhs_3_3_4", r"\b\d{3}[\s-]?\d{3}[\s-]?\d{4}\b", 0.5)],
        context=["nhs", "number", "patient"],
    ))
    analyzer.registry.add_recognizer(PatternRecognizer(
        supported_entity="UK_POSTCODE",
        patterns=[Pattern("uk_postcode", r"\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b", 0.6)],
    ))
    return analyzer


@lru_cache(maxsize=1)
def _anonymizer() -> AnonymizerEngine:
    return AnonymizerEngine()


def redact_pii(text: str) -> str:
    """Remove personal data before text is sent to the AI provider."""
    if not text.strip():
        return text
    text = redact_obvious_pii(text)
    results = _analyzer().analyze(
        text=text, language="en", entities=list(PLACEHOLDERS), score_threshold=0.4
    )
    operators = {
        entity: OperatorConfig("replace", {"new_value": placeholder})
        for entity, placeholder in PLACEHOLDERS.items()
    }
    return _anonymizer().anonymize(text=text, analyzer_results=results, operators=operators).text
