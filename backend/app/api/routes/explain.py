"""
Query Explanation API Route (Async)
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from app.services.explanation_engine import ExplanationEngine
from app.utils.logging import logger

router = APIRouter()


class ExplainRequest(BaseModel):
    sql_query: str
    detailed: Optional[bool] = True


class ExplainResponse(BaseModel):
    simple_explanation: str
    detailed_explanation: str
    clauses: Dict[str, Any]
    tables: List[str]
    columns: List[str]
    operations: List[str]
    conditions: List[str]
    query_type: str
    complexity: str


@router.post("/", response_model=ExplainResponse)
async def explain_query(request: ExplainRequest):
    """
    Explain a SQL query in simple language.
    """
    try:
        logger.info(f"📖 Explaining query: {request.sql_query[:100]}...")
        
        engine = ExplanationEngine()
        result = await engine.explain(request.sql_query)
        
        return ExplainResponse(
            simple_explanation=result["simple_explanation"],
            detailed_explanation=result["detailed_explanation"] if request.detailed else result["simple_explanation"],
            clauses=result["clauses"],
            tables=result["tables"],
            columns=result["columns"],
            operations=result["operations"],
            conditions=result["conditions"],
            query_type=result["query_type"],
            complexity=result["complexity"]
        )
        
    except Exception as e:
        logger.error(f"Error explaining query: {e}")
        raise HTTPException(status_code=500, detail=str(e))