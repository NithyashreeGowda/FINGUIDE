
"""Authenticated decision-readiness API for FinGuide."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from auth import get_current_user
from database import profiles
from decision_engine import evaluate_decision
from company_master import Nifty500CompanyMaster

router = APIRouter(prefix="/api/decision", tags=["Decision"])


class DecisionRequest(BaseModel):
    # User supplies a financial question, not validation scores.
    query: str = Field(..., min_length=3, max_length=1000)
    company: str | None = None
    symbol: str | None = None
    financial_year: str | None = None



def _resolve_company_symbol(
    company: str | None,
    symbol: str | None,
) -> str | None:
    """Resolve exact company names/symbols against verified master records."""
    if not (company and company.strip()) and not (symbol and symbol.strip()):
        return None

    try:
        companies = Nifty500CompanyMaster().list_companies()
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Verified company data is unavailable; retry later.",
        ) from exc

    verified = [
        item for item in companies
        if item.get("source_verification_status") == "verified"
    ]

    company_match = None
    symbol_match = None

    if company and company.strip():
        requested_name = company.strip().casefold()
        matches = [
            item for item in verified
            if isinstance(item.get("name"), str)
            and item["name"].strip().casefold() == requested_name
        ]
        if len(matches) != 1:
            raise HTTPException(
                status_code=422,
                detail="Company must match exactly one verified company name.",
            )
        company_match = matches[0]

    if symbol and symbol.strip():
        requested_symbol = symbol.strip().upper()
        matches = [
            item for item in verified
            if isinstance(item.get("symbol"), str)
            and item["symbol"].strip().upper() == requested_symbol
        ]
        if len(matches) != 1:
            raise HTTPException(
                status_code=422,
                detail="Symbol must match exactly one verified company symbol.",
            )
        symbol_match = matches[0]

    if (
        company_match is not None
        and symbol_match is not None
        and company_match.get("symbol", "").upper()
        != symbol_match.get("symbol", "").upper()
    ):
        raise HTTPException(
            status_code=422,
            detail="The supplied company name and symbol refer to different companies.",
        )

    resolved = company_match or symbol_match
    return resolved["symbol"].strip().upper()

@router.post("/evaluate")
def evaluate_readiness(
    request: DecisionRequest,
    user: dict = Depends(get_current_user),
):
    """Evaluate decision readiness using actual RAG evidence validation."""

    profile_doc = profiles.find_one({"user_id": str(user["_id"])})

    if not profile_doc:
        raise HTTPException(
            status_code=404,
            detail="Please create your financial profile first.",
        )

    profile_fields = (
        "age",
        "income",
        "monthly_expenses",
        "investment_amount",
        "investment_horizon",
        "financial_goal",
        "risk_preference",
        "risk_capacity",
        "existing_investments",
        "liquidity_requirement",
        "liabilities",
        "target_return_percent",
    )
    profile = {field: profile_doc.get(field) for field in profile_fields}

    # Default to failure. Evidence is trusted only if real retrieval
    # and the existing validator both complete successfully.
    evidence_validation = {
        "evidence_valid": False,
        "status": "NOT_CHECKED",
        "source_validation": [],
    }
    evidence_count = 0

    resolved_symbol = _resolve_company_symbol(request.company, request.symbol)

    try:
        # Reuse the existing RAG services; do not initialize a second index.
        from rag.rag_api import retriever, source_registry
        from rag.evidence_validator import validate_evidence

        results = retriever.retrieve(
        query=request.query,
        top_k=5,
        company=None,
        # Use the canonical symbol to handle company-name aliases.
        symbol=resolved_symbol,
        financial_year=request.financial_year,
         
        )

        evidence = []
        for result in results:
            item = dict(result)
            if not item.get("date"):
                item["date"] = None
            evidence.append(item)

        evidence_count = len(evidence)

        evidence_validation = validate_evidence(
            evidence_results=evidence,
            freshness_period_months=12,
            requested_financial_year=request.financial_year,
            registry=source_registry,
        )

    except Exception:
        # Fail closed if retrieval or validation is unavailable.
        evidence_validation = {
            "evidence_valid": False,
            "status": "RETRIEVAL_OR_VALIDATION_FAILED",
            "source_validation": [],
        }

    # No calculation has been validated for this request.
    numerical_validation = {
        "valid": False,
        "reliability_score": 0,
        "status": "NOT_CHECKED",
    }

    # Representation robustness is not implemented yet.
    robustness_score = None

    decision = evaluate_decision(
        profile=profile,
        evidence_validation=evidence_validation,
        numerical_validation=numerical_validation,
        robustness_score=robustness_score,
    )

    return {
        "query": request.query,
        "decision": decision,
        "evidence_validation": evidence_validation,
        "evidence_count": evidence_count,
        "recommendation": None,
        "message": (
            "Recommendation is blocked until all required validation checks pass. "
            f"Evidence validation status: {evidence_validation.get('status', 'UNKNOWN')}. "
            "Numerical validation and representation-robustness checks must also "
            "pass before recommendation generation is allowed."
        ),
    }
