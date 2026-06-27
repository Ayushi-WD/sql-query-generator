"""
Database Schema API Route
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from app.services.schema_understander import SchemaUnderstander
from app.utils.logging import logger

router = APIRouter()


class TableInfo(BaseModel):
    name: str
    columns: List[Dict[str, Any]]
    row_count: int


class SchemaResponse(BaseModel):
    tables: List[TableInfo]
    relationships: List[Dict[str, str]]


@router.get("/", response_model=SchemaResponse)
async def get_schema(database_id: Optional[int] = None):
    """
    Get database schema information.
    """
    try:
        logger.info("Fetching schema...")
        
        schema_understander = SchemaUnderstander()
        schema_info = schema_understander.get_schema_info(database_id)
        
        return SchemaResponse(
            tables=schema_info["tables"],
            relationships=schema_info["relationships"]
        )
    except Exception as e:
        logger.error(f"Error fetching schema: {e}")
        raise HTTPException(status_code=500, detail=str(e))