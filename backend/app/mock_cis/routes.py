"""
JudgeAI CCMS — Mock CIS API
Simulates the Court Information System (CIS) case metadata lookup.
Returns realistic case data for demonstration purposes.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Optional

router = APIRouter(prefix="/api/mock-cis", tags=["Mock CIS"])

# Realistic mock case database
MOCK_CASES: Dict[str, Dict] = {
    "WP/1234/2024": {
        "case_number": "WP/1234/2024",
        "court": "Karnataka High Court",
        "filed_date": "2024-01-15",
        "petitioner": "State of Karnataka",
        "respondent": "M/s ABC Constructions Pvt Ltd",
        "case_type": "Writ Petition",
        "bench": "Division Bench",
        "status": "Disposed",
    },
    "WP/5678/2024": {
        "case_number": "WP/5678/2024",
        "court": "Karnataka High Court",
        "filed_date": "2023-11-20",
        "petitioner": "Ramesh Kumar",
        "respondent": "State of Karnataka, Department of Personnel",
        "case_type": "Service Matter",
        "bench": "Single Bench",
        "status": "Disposed",
    },
    "WP/9012/2025": {
        "case_number": "WP/9012/2025",
        "court": "Karnataka High Court",
        "filed_date": "2025-01-10",
        "petitioner": "Farmers Cooperative Society",
        "respondent": "State of Karnataka, Revenue Department",
        "case_type": "Land Acquisition",
        "bench": "Division Bench",
        "status": "Disposed",
    },
}


def get_mock_case_data(case_number: str) -> Optional[Dict]:
    """Get mock CIS data for a case number. Used internally by intake."""
    return MOCK_CASES.get(case_number)


@router.get("/case/{case_number}")
async def lookup_case(case_number: str):
    """
    Simulates CIS case metadata lookup.
    Returns realistic case information for the given case number.
    """
    data = get_mock_case_data(case_number)
    if not data:
        # Generate generic data for unknown case numbers
        return {
            "case_number": case_number,
            "court": "High Court",
            "filed_date": "2024-01-01",
            "petitioner": "Unknown Petitioner",
            "respondent": "Unknown Respondent",
            "case_type": "General",
            "bench": "Single Bench",
            "status": "Unknown",
        }
    return data
