"""
Query Execution API Route
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from app.services.query_executor import QueryExecutor
from app.utils.logging import logger

router = APIRouter()


class ExecuteRequest(BaseModel):
    sql_query: str
    database_type: Optional[str] = "postgresql"


class ExecuteResponse(BaseModel):
    success: bool
    error: Optional[str] = None
    row_count: int
    data: List[Dict[str, Any]]
    execution_time: float
    message: Optional[str] = None
    validation: Dict[str, Any]


@router.post("/", response_model=ExecuteResponse)
async def execute_query(request: ExecuteRequest):
    """
    Execute a SQL query safely.
    """
    try:
        logger.info(f"Executing query: {request.sql_query[:100]}...")
        
        executor = QueryExecutor()
        result = executor.execute(request.sql_query, request.database_type)
        
        return ExecuteResponse(
            success=result["success"],
            error=result.get("error"),
            row_count=result["row_count"],
            data=result["data"],
            execution_time=result["execution_time"],
            message=result.get("message"),
            validation=result.get("validation", {})
        )
        
    except Exception as e:
        logger.error(f"Error executing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))