"""
Query Validation API Route
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

from app.services.query_validator import QueryValidator
from app.utils.logging import logger

router = APIRouter()


class ValidateRequest(BaseModel):
    sql_query: str
    database_type: Optional[str] = "postgresql"


class ValidateResponse(BaseModel):
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    suggestions: List[str]
    summary: str


@router.post("/", response_model=ValidateResponse)
async def validate_query(request: ValidateRequest):
    """
    Validate SQL query syntax and suggest optimizations.
    """
    try:
        logger.info("Validating query...")
        
        validator = QueryValidator()
        result = validator.validate(request.sql_query, request.database_type)
        
        return ValidateResponse(
            is_valid=result["is_valid"],
            errors=result["errors"],
            warnings=result["warnings"],
            suggestions=result["suggestions"],
            summary=result["summary"]
        )
        
    except Exception as e:
        logger.error(f"Error validating query: {e}")
        raise HTTPException(status_code=500, detail=str(e))