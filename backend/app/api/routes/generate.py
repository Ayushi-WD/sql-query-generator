"""
Query Generation API Route - Complete Working Version
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from app.services.prompt_processor import PromptProcessor
from app.services.schema_understander import SchemaUnderstander
from app.services.query_generator import QueryGenerator
from app.utils.logging import logger

router = APIRouter()


class GenerateRequest(BaseModel):
    natural_language: str
    database_id: Optional[int] = None
    num_alternatives: Optional[int] = 3


class QueryOption(BaseModel):
    sql: str
    variation: int
    approach: str
    explanation: Optional[str] = None
    estimated_rows: Optional[int] = None
    affected_tables: Optional[List[str]] = None
    complexity: Optional[str] = None


class GenerateResponse(BaseModel):
    queries: List[QueryOption]
    selected_index: int
    total_alternatives: int


@router.post("/", response_model=GenerateResponse)
async def generate_query(request: GenerateRequest):
    """
    Generate SQL query from natural language.
    """
    try:
        logger.info(f"📝 Generating query for: {request.natural_language[:100]}...")
        
        # Step 1: Process the prompt
        processor = PromptProcessor()
        processed = processor.process(request.natural_language)
        logger.info(f"   ✅ Intent detected: {processed['intent']}")
        logger.info(f"   ✅ Tables found: {processed['entities'].get('tables', [])}")
        
        # Step 2: Get schema information
        schema_understander = SchemaUnderstander()
        schema_info = schema_understander.get_schema_info(request.database_id)
        logger.info(f"   ✅ Schema loaded: {len(schema_info.get('tables', []))} tables")
        logger.info(f"   ✅ Relationships: {len(schema_info.get('relationships', []))}")
        
        # Step 3: Map user requirements to schema
        mapped = schema_understander.map_user_requirements(
            request.natural_language,
            schema_info
        )
        logger.info(f"   ✅ Mapped tables: {mapped.get('tables', [])}")
        logger.info(f"   ✅ Needs JOIN: {mapped.get('needs_join', False)}")
        logger.info(f"   ✅ Needs LEFT JOIN: {mapped.get('needs_left_join', False)}")
        logger.info(f"   ✅ Suggested JOINs: {len(mapped.get('suggested_joins', []))}")
        
        # Step 4: Pass mapping to schema_info for the generator
        schema_info['mapped'] = mapped
        
        # Step 5: Generate SQL queries
        generator = QueryGenerator()
        result = await generator.generate(
            processed,
            schema_info,
            num_alternatives=request.num_alternatives
        )
        
        logger.info(f"   ✅ Generated {result['total']} query alternatives")
        
        # Step 6: Format response
        return GenerateResponse(
            queries=result["queries"],
            selected_index=0,
            total_alternatives=result["total"]
        )
        
    except Exception as e:
        logger.error(f"❌ Error generating query: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))