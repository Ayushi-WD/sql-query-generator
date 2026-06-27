"""
Query Executor - Module 7
Executes queries safely, tracks history
"""
import time
from typing import Dict, List, Any, Optional
from sqlalchemy import text, inspect
from app.core.database import engine, SessionLocal
from app.utils.logging import logger


class QueryExecutor:
    """Execute SQL queries safely with history tracking."""
    
    def __init__(self):
        self.history = []
        self.max_history = 100
        logger.info("QueryExecutor initialized")
    
    def execute(self, sql_query: str, database_type: str = "postgresql") -> Dict[str, Any]:
        """
        Execute a SQL query safely.
        
        Args:
            sql_query: The SQL query to execute
            database_type: Database type
            
        Returns:
            Dict with execution results
        """
        try:
            logger.info(f"⚡ Executing query: {sql_query[:100]}...")
            
            # Validate first (optional, but recommended)
            from app.services.query_validator import QueryValidator
            validator = QueryValidator()
            validation = validator.validate(sql_query, database_type)
            
            # Check if query is valid
            if not validation["is_valid"]:
                return {
                    "success": False,
                    "error": f"Query validation failed: {', '.join(validation['errors'])}",
                    "validation": validation,
                    "row_count": 0,
                    "data": [],
                    "execution_time": 0,
                }
            
            # Check for dangerous operations
            sql_upper = sql_query.upper()
            dangerous_ops = ["DROP", "TRUNCATE", "ALTER"]
            for op in dangerous_ops:
                if op in sql_upper:
                    return {
                        "success": False,
                        "error": f"{op} operations are not allowed for safety",
                        "validation": validation,
                        "row_count": 0,
                        "data": [],
                        "execution_time": 0,
                    }
            
            # Start timer
            start_time = time.time()
            
            # Execute the query
            with engine.connect() as conn:
                # Begin transaction
                trans = conn.begin()
                
                try:
                    # Execute
                    result = conn.execute(text(sql_query))
                    
                    # Get results
                    data = []
                    row_count = 0
                    
                    # Check if SELECT
                    if "SELECT" in sql_upper:
                        columns = result.keys()
                        for row in result:
                            row_count += 1
                            data.append(dict(zip(columns, row)))
                    else:
                        row_count = result.rowcount
                    
                    # Commit
                    trans.commit()
                    
                    # Calculate execution time
                    execution_time = (time.time() - start_time) * 1000  # ms
                    
                    # Add to history
                    self._add_history(sql_query, row_count, execution_time, "success")
                    
                    return {
                        "success": True,
                        "error": None,
                        "validation": validation,
                        "row_count": row_count,
                        "data": data,
                        "execution_time": round(execution_time, 2),
                        "message": f"Query executed successfully. {row_count} rows affected."
                    }
                    
                except Exception as e:
                    trans.rollback()
                    raise e
            
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            
            # Add to history as failure
            self._add_history(sql_query, 0, 0, "error", str(e))
            
            return {
                "success": False,
                "error": str(e),
                "validation": validation if 'validation' in locals() else {},
                "row_count": 0,
                "data": [],
                "execution_time": 0,
            }
    
    def get_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get query execution history."""
        return self.history[-limit:]
    
    def clear_history(self) -> None:
        """Clear execution history."""
        self.history = []
        logger.info("History cleared")
    
    def _add_history(self, sql: str, row_count: int, execution_time: float, status: str, error: str = None) -> None:
        """Add to history."""
        entry = {
            "timestamp": time.time(),
            "sql": sql[:200] + ("..." if len(sql) > 200 else ""),
            "row_count": row_count,
            "execution_time": execution_time,
            "status": status,
            "error": error,
        }
        self.history.append(entry)
        
        # Keep history limited
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get execution statistics."""
        if not self.history:
            return {
                "total_queries": 0,
                "successful": 0,
                "failed": 0,
                "total_rows_affected": 0,
                "avg_execution_time": 0,
            }
        
        successful = [h for h in self.history if h["status"] == "success"]
        failed = [h for h in self.history if h["status"] == "error"]
        
        return {
            "total_queries": len(self.history),
            "successful": len(successful),
            "failed": len(failed),
            "total_rows_affected": sum(h.get("row_count", 0) for h in successful),
            "avg_execution_time": round(sum(h.get("execution_time", 0) for h in self.history) / len(self.history), 2),
        }