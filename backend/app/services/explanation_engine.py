"""
Explanation Engine - Module 4 (Async Version)
Explains SQL queries in simple, non-technical language
"""
import re
from typing import Dict, List, Any, Optional
from app.utils.logging import logger
from app.services.ai_providers import AIProviderFactory


class ExplanationEngine:
    """Explain SQL queries in simple language."""
    
    def __init__(self):
        self.ai_provider = AIProviderFactory.get_provider()
        logger.info("ExplanationEngine initialized")
    
    async def explain(self, sql_query: str) -> Dict[str, Any]:
        """
        Explain a SQL query in simple language.
        
        Args:
            sql_query: The SQL query to explain
            
        Returns:
            Dict containing explanation, clauses, tables, operations
        """
        try:
            logger.info(f"📖 Explaining query: {sql_query[:100]}...")
            
            # Parse the query
            parsed = self._parse_query(sql_query)
            
            # Generate simple explanation
            simple_explanation = self._generate_simple_explanation(parsed)
            
            # Generate detailed explanation using AI (async)
            detailed_explanation = await self._generate_ai_explanation(sql_query, simple_explanation)
            
            return {
                "simple_explanation": simple_explanation,
                "detailed_explanation": detailed_explanation,
                "clauses": parsed.get("clauses", {}),
                "tables": parsed.get("tables", []),
                "columns": parsed.get("columns", []),
                "operations": parsed.get("operations", []),
                "conditions": parsed.get("conditions", []),
                "query_type": parsed.get("query_type", "SELECT"),
                "complexity": parsed.get("complexity", "simple"),
            }
            
        except Exception as e:
            logger.error(f"Error explaining query: {e}")
            return self._fallback_explanation(sql_query)
    
    def _parse_query(self, sql: str) -> Dict[str, Any]:
        """Parse SQL query to extract components."""
        sql_upper = sql.upper()
        sql_lower = sql.lower()
        
        parsed = {
            "clauses": {},
            "tables": [],
            "columns": [],
            "operations": [],
            "conditions": [],
            "query_type": "SELECT",
            "complexity": "simple",
        }
        
        # Detect query type
        if "SELECT" in sql_upper:
            parsed["query_type"] = "SELECT"
        elif "INSERT" in sql_upper:
            parsed["query_type"] = "INSERT"
        elif "UPDATE" in sql_upper:
            parsed["query_type"] = "UPDATE"
        elif "DELETE" in sql_upper:
            parsed["query_type"] = "DELETE"
        
        # Extract SELECT columns
        select_match = re.search(r'SELECT\s+(.*?)\s+FROM', sql, re.IGNORECASE)
        if select_match:
            columns_str = select_match.group(1).strip()
            if columns_str == "*":
                parsed["columns"].append("all columns")
            else:
                # Split by commas (simple parsing)
                for col in columns_str.split(','):
                    col = col.strip()
                    if ' AS ' in col.upper():
                        col = col.split(' AS ')[0].strip()
                    if ' ' in col:
                        col = col.split(' ')[0].strip()
                    parsed["columns"].append(col)
        
        # Extract tables
        from_match = re.search(r'FROM\s+([^\s;]+)', sql, re.IGNORECASE)
        if from_match:
            parsed["tables"].append(from_match.group(1).strip())
        
        # Also check for JOIN
        join_match = re.findall(r'JOIN\s+([^\s]+)', sql, re.IGNORECASE)
        for table in join_match:
            if table not in parsed["tables"]:
                parsed["tables"].append(table)
        
        # Extract WHERE conditions
        where_match = re.search(r'WHERE\s+(.*?)(?:ORDER BY|GROUP BY|LIMIT|$)', sql, re.IGNORECASE | re.DOTALL)
        if where_match:
            conditions = where_match.group(1).strip()
            # Split by AND/OR (simple parsing)
            for cond in re.split(r'\s+AND\s+|\s+OR\s+', conditions, flags=re.IGNORECASE):
                cond = cond.strip()
                if cond:
                    parsed["conditions"].append(cond)
        
        # Extract ORDER BY
        order_match = re.search(r'ORDER BY\s+(.*?)(?:LIMIT|$)', sql, re.IGNORECASE)
        if order_match:
            parsed["operations"].append("sorting")
        
        # Extract GROUP BY
        group_match = re.search(r'GROUP BY\s+(.*?)(?:HAVING|ORDER BY|LIMIT|$)', sql, re.IGNORECASE)
        if group_match:
            parsed["operations"].append("grouping")
        
        # Extract LIMIT
        limit_match = re.search(r'LIMIT\s+(\d+)', sql, re.IGNORECASE)
        if limit_match:
            parsed["operations"].append(f"limit_{limit_match.group(1)}")
        
        # Detect JOIN
        if "JOIN" in sql_upper:
            parsed["operations"].append("join")
        
        # Determine complexity
        complexity_score = 0
        if "JOIN" in sql_upper:
            complexity_score += 2
        if "WHERE" in sql_upper:
            complexity_score += 1
        if "GROUP BY" in sql_upper:
            complexity_score += 1
        if "HAVING" in sql_upper:
            complexity_score += 1
        if "UNION" in sql_upper:
            complexity_score += 2
        if sql_upper.count("SELECT") > 1:
            complexity_score += 2
        
        if complexity_score >= 4:
            parsed["complexity"] = "complex"
        elif complexity_score >= 2:
            parsed["complexity"] = "medium"
        else:
            parsed["complexity"] = "simple"
        
        # Store clauses for display
        parsed["clauses"] = {
            "SELECT": select_match.group(1).strip() if select_match else "*",
            "FROM": from_match.group(1).strip() if from_match else "unknown",
            "WHERE": where_match.group(1).strip() if where_match else "none",
            "LIMIT": limit_match.group(1) if limit_match else "none",
        }
        
        return parsed
    
    def _generate_simple_explanation(self, parsed: Dict) -> str:
        """Generate a simple explanation from parsed query."""
        query_type = parsed.get("query_type", "SELECT")
        tables = parsed.get("tables", [])
        columns = parsed.get("columns", [])
        conditions = parsed.get("conditions", [])
        operations = parsed.get("operations", [])
        
        # Build explanation
        parts = []
        
        if query_type == "SELECT":
            if columns and columns[0] != "all columns":
                parts.append(f"Retrieves {', '.join(columns[:3])}")
                if len(columns) > 3:
                    parts.append(f"and {len(columns)-3} more columns")
            else:
                parts.append("Retrieves all columns")
            
            if tables:
                parts.append(f"from {', '.join(tables)}")
            
            if conditions:
                parts.append(f"where {', '.join(conditions[:2])}")
                if len(conditions) > 2:
                    parts.append(f"and {len(conditions)-2} more conditions")
            
            if "join" in operations:
                parts.append("combining data from multiple tables")
            
            if "sorting" in operations:
                parts.append("sorted by specified columns")
            
            if "grouping" in operations:
                parts.append("grouped for aggregation")
            
        elif query_type == "INSERT":
            parts.append(f"Adds new records to {', '.join(tables)}")
        
        elif query_type == "UPDATE":
            parts.append(f"Updates records in {', '.join(tables)}")
            if conditions:
                parts.append(f"where {', '.join(conditions)}")
        
        elif query_type == "DELETE":
            parts.append(f"Removes records from {', '.join(tables)}")
            if conditions:
                parts.append(f"where {', '.join(conditions)}")
        
        # Join parts into a sentence
        if not parts:
            return f"This query performs a {query_type} operation on the database."
        
        explanation = " ".join(parts).capitalize()
        
        # Add complexity indicator
        complexity = parsed.get("complexity", "simple")
        if complexity == "complex":
            explanation += " This is a complex query that may require optimization."
        elif complexity == "medium":
            explanation += " This is a moderately complex query."
        
        return explanation + "."
    
    async def _generate_ai_explanation(self, sql: str, simple_explanation: str) -> str:
        """Generate a more detailed AI explanation (async)."""
        try:
            prompt = f"""Explain this SQL query in simple, non-technical language for a business user:

SQL Query:
{sql}

Keep it brief (2-3 sentences) and focus on what data is being retrieved or what action is being performed."""
            
            response = await self.ai_provider.generate(prompt, temperature=0.3)
            if response and len(response.strip()) > 10:
                return response.strip()
            return simple_explanation
            
        except Exception as e:
            logger.warning(f"AI explanation failed, using simple explanation: {e}")
            return simple_explanation
    
    def _fallback_explanation(self, sql: str) -> Dict[str, Any]:
        """Return fallback explanation."""
        return {
            "simple_explanation": "This query performs a database operation.",
            "detailed_explanation": "This query performs a database operation.",
            "clauses": {},
            "tables": [],
            "columns": [],
            "operations": [],
            "conditions": [],
            "query_type": "UNKNOWN",
            "complexity": "simple",
        }