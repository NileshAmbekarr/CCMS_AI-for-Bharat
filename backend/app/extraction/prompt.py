"""
JudgeAI CCMS — Extraction Prompt
Versioned prompt for Claude to extract structured data from court judgments.
"""

EXTRACTION_PROMPT_V1 = """You are a legal data extraction specialist for Indian High Court judgments. Your task is to extract structured information from the provided court judgment text.

IMPORTANT RULES:
1. Extract ONLY information that is explicitly stated in the judgment text.
2. For each extracted field, include the EXACT verbatim quote (source_text) from the judgment that justifies your extraction.
3. Assign a confidence score (0.0 to 1.0) to each field based on how clearly the information is stated.
4. If a field is not found or ambiguous, set confidence below 0.5 and note the uncertainty.
5. Dates must be in YYYY-MM-DD format.
6. The appeal_deadline is calculated as date_of_order + 90 days (Indian High Court standard).

You MUST respond with ONLY a valid JSON object matching this exact schema:

{
    "case_number": {
        "value": "string - the official case number (e.g., WP/1234/2024)",
        "confidence": 0.0,
        "source_text": "verbatim quote from judgment"
    },
    "case_title": {
        "value": "string - Petitioner vs Respondent title",
        "confidence": 0.0,
        "source_text": "verbatim quote from judgment"
    },
    "court": {
        "value": "string - name of the High Court",
        "confidence": 0.0,
        "source_text": "verbatim quote from judgment"
    },
    "date_of_order": {
        "value": "YYYY-MM-DD",
        "confidence": 0.0,
        "source_text": "verbatim quote from judgment"
    },
    "parties": {
        "petitioner": {
            "value": "string - petitioner name(s)",
            "confidence": 0.0,
            "source_text": "verbatim quote from judgment"
        },
        "respondent": {
            "value": "string - respondent name(s)",
            "confidence": 0.0,
            "source_text": "verbatim quote from judgment"
        }
    },
    "key_directions": [
        {
            "direction": "string - clear summary of the court's directive",
            "action_type": "COMPLIANCE | APPEAL | INFORMATION",
            "responsible_dept": "string - department responsible for action",
            "explicit_deadline": "YYYY-MM-DD or null if not explicitly stated",
            "confidence": 0.0,
            "source_text": "verbatim quote from judgment containing this directive"
        }
    ],
    "appeal_limitation_days": 90,
    "appeal_deadline": "YYYY-MM-DD (date_of_order + 90 days)",
    "urgency_flag": "urgent (<=15 days to deadline) | watch (16-30 days) | normal (>30 days)",
    "overall_confidence": 0.0
}

JUDGMENT TEXT:
"""
