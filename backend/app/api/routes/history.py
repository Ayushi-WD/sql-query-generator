"""
Query History API Route
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from app.services.query_executor import QueryExecutor
from app.utils.logging import logger

router = APIRouter()


class HistoryResponse(BaseModel):
    history: List[Dict[str, Any]]
    total: int
    statistics: Dict[str, Any]


@router.get("/", response_model=HistoryResponse)
async def get_history(limit: Optional[int] = 10):
    """
    Get query execution history.
    """
    try:
        logger.info("Fetching query history...")
        
        executor = QueryExecutor()
        history = executor.get_history(limit)
        statistics = executor.get_statistics()
        
        return HistoryResponse(
            history=history,
            total=len(history),
            statistics=statistics
        )
        
    except Exception as e:
        logger.error(f"Error fetching history: {e}")
        raise HTTPException(status_code=500, detail=str(e))