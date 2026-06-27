"""
Impact Analyzer - Module 5
Analyzes query impact, estimates rows, detects risks
"""
import re
from typing import Dict, List, Any, Optional
from app.utils.logging import logger


class ImpactAnalyzer:
    """Analyze SQL query impact and risks."""
    
    def __init__(self):
        logger.info("ImpactAnalyzer initialized")
    
    def analyze(self, sql_query: str, schema_info: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Analyze the impact of a SQL query.
        
        Args:
            sql_query: The SQL query to analyze
            schema_info: Optional schema information for better estimates
            
        Returns:
            Dict with impact analysis
        """
        try:
            logger.info(f"📊 Analyzing impact of: {sql_query[:100]}...")
            
            # Parse the query
            parsed = self._parse_query(sql_query)
            
            # Estimate rows affected
            row_estimate = self._estimate_rows(sql_query, parsed, schema_info)
            
            # Detect risks
            risks = self._detect_risks(sql_query, parsed)
            
            # Analyze performance impact
            performance_impact = self._analyze_performance(sql_query, parsed)
            
            # Generate warnings
            warnings = self._generate_warnings(risks, parsed)
            
            # Generate suggestions
            suggestions = self._generate_suggestions(risks, parsed)
            
            return {
                "query_type": parsed.get("query_type", "SELECT"),
                "estimated_rows": row_estimate,
                "has_where_clause": parsed.get("has_where", False),
                "has_limit": parsed.get("has_limit", False),
                "has_join": parsed.get("has_join", False),
                "risks": risks,
                "warnings": warnings,
                "suggestions": suggestions,
                "performance_impact": performance_impact,
                "risk_level": self._calculate_risk_level(risks),
                "tables_affected": parsed.get("tables", []),
            }
            
        except Exception as e:
            logger.error(f"Error analyzing impact: {e}")
            return self._fallback_analysis(sql_query)
    
    def _parse_query(self, sql: str) -> Dict[str, Any]:
        """Parse SQL to extract key information."""
        sql_upper = sql.upper()
        sql_lower = sql.lower()
        
        parsed = {
            "query_type": "SELECT",
            "tables": [],
            "has_where": False,
            "has_limit": False,
            "has_join": False,
            "has_subquery": False,
            "is_risky": False,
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
        elif "DROP" in sql_upper:
            parsed["query_type"] = "DROP"
        elif "TRUNCATE" in sql_upper:
            parsed["query_type"] = "TRUNCATE"
        elif "ALTER" in sql_upper:
            parsed["query_type"] = "ALTER"
        
        # Check for WHERE clause
        if "WHERE" in sql_upper:
            parsed["has_where"] = True
        
        # Check for LIMIT
        if "LIMIT" in sql_upper:
            parsed["has_limit"] = True
        
        # Check for JOIN
        if "JOIN" in sql_upper:
            parsed["has_join"] = True
        
        # Check for subquery
        if sql_upper.count("SELECT") > 1:
            parsed["has_subquery"] = True
        
        # Extract tables
        from_match = re.search(r'FROM\s+([^\s;]+)', sql, re.IGNORECASE)
        if from_match:
            parsed["tables"].append(from_match.group(1).strip())
        
        # Extract UPDATE table
        update_match = re.search(r'UPDATE\s+([^\s]+)', sql, re.IGNORECASE)
        if update_match:
            parsed["tables"].append(update_match.group(1).strip())
        
        # Extract INSERT INTO table
        insert_match = re.search(r'INSERT\s+INTO\s+([^\s]+)', sql, re.IGNORECASE)
        if insert_match:
            parsed["tables"].append(insert_match.group(1).strip())
        
        # Extract DELETE FROM table
        delete_match = re.search(r'DELETE\s+FROM\s+([^\s]+)', sql, re.IGNORECASE)
        if delete_match:
            parsed["tables"].append(delete_match.group(1).strip())
        
        # Join tables
        join_match = re.findall(r'JOIN\s+([^\s]+)', sql, re.IGNORECASE)
        for table in join_match:
            if table not in parsed["tables"]:
                parsed["tables"].append(table)
        
        # Detect risky operations
        query_type = parsed["query_type"]
        if query_type in ["DELETE", "UPDATE", "DROP", "TRUNCATE", "ALTER"]:
            parsed["is_risky"] = True
            
            # Extra risky if no WHERE clause
            if query_type in ["DELETE", "UPDATE"] and not parsed["has_where"]:
                parsed["is_risky"] = True
                parsed["risk_reason"] = f"{query_type} without WHERE clause"
        
        return parsed
    
    def _estimate_rows(self, sql: str, parsed: Dict, schema_info: Optional[Dict]) -> int:
        """Estimate number of rows affected."""
        query_type = parsed.get("query_type", "SELECT")
        
        # Check for LIMIT in SELECT queries
        if query_type == "SELECT":
            limit_match = re.search(r'LIMIT\s+(\d+)', sql, re.IGNORECASE)
            if limit_match:
                return int(limit_match.group(1))
        
        # Check for COUNT
        if "COUNT(" in sql.upper():
            return 1
        
        # If no WHERE clause for DELETE/UPDATE, estimate all rows
        if query_type in ["DELETE", "UPDATE"] and not parsed.get("has_where", False):
            return -1  # All rows
        
        # Estimate based on schema info if available
        if schema_info and parsed.get("tables"):
            for table in schema_info.get("tables", []):
                if table["name"] in parsed["tables"]:
                    row_count = table.get("row_count", 100)
                    
                    if query_type == "SELECT":
                        if parsed.get("has_where"):
                            return min(row_count // 5, 50)  # ~20% of rows
                        else:
                            return min(row_count, 100)  # Up to 100 rows
                    
                    elif query_type in ["UPDATE", "DELETE"]:
                        if parsed.get("has_where"):
                            return min(row_count // 10, 50)  # ~10% of rows
                        else:
                            return row_count  # All rows
        
        # Default estimates
        estimates = {
            "SELECT": 10,
            "INSERT": 1,
            "UPDATE": 5,
            "DELETE": 5,
            "DROP": 0,
            "TRUNCATE": -1,
            "ALTER": 0,
        }
        
        return estimates.get(query_type, 10)
    
    def _detect_risks(self, sql: str, parsed: Dict) -> List[Dict[str, Any]]:
        """Detect risks in the query."""
        risks = []
        sql_upper = sql.upper()
        query_type = parsed.get("query_type", "SELECT")
        
        # 1. DELETE or UPDATE without WHERE
        if query_type in ["DELETE", "UPDATE"] and not parsed.get("has_where", False):
            risks.append({
                "type": "no_where_clause",
                "severity": "high",
                "description": f"{query_type} operation without WHERE clause",
                "impact": "Will affect ALL rows in the table",
                "suggestion": "Add a WHERE clause to limit the operation"
            })
        
        # 2. DROP or TRUNCATE
        if query_type in ["DROP", "TRUNCATE"]:
            risks.append({
                "type": "destructive_operation",
                "severity": "critical",
                "description": f"{query_type} operation will permanently remove data",
                "impact": "Data cannot be recovered",
                "suggestion": "Verify this operation and consider backing up"
            })
        
        # 3. INSERT without column specification
        if query_type == "INSERT" and "INSERT INTO" in sql_upper and "VALUES" in sql_upper:
            # Check if columns are specified
            insert_match = re.search(r'INSERT\s+INTO\s+(\w+)\s*\(', sql, re.IGNORECASE)
            if not insert_match:
                risks.append({
                    "type": "implicit_insert",
                    "severity": "medium",
                    "description": "INSERT without specifying column names",
                    "impact": "Must match table structure exactly",
                    "suggestion": "Specify columns explicitly for clarity"
                })
        
        # 4. Complex JOIN may be slow
        if parsed.get("has_join", False) and parsed.get("has_subquery", False):
            risks.append({
                "type": "complex_query",
                "severity": "low",
                "description": "Complex query with multiple joins and subqueries",
                "impact": "May be slow on large datasets",
                "suggestion": "Consider optimizing or breaking into smaller queries"
            })
        
        # 5. SELECT * with JOIN
        if "*" in sql_upper and parsed.get("has_join", False):
            risks.append({
                "type": "select_star_with_join",
                "severity": "low",
                "description": "SELECT * with JOIN may return duplicate columns",
                "impact": "May return unexpected results",
                "suggestion": "Specify only the columns you need"
            })
        
        return risks
    
    def _analyze_performance(self, sql: str, parsed: Dict) -> Dict[str, Any]:
        """Analyze performance impact."""
        sql_upper = sql.upper()
        
        performance = {
            "score": 100,  # Start with perfect score
            "issues": [],
            "suggestions": [],
        }
        
        # Check for issues
        if not parsed.get("has_where", False) and parsed.get("query_type") in ["SELECT", "UPDATE", "DELETE"]:
            performance["score"] -= 20
            performance["issues"].append("No WHERE clause - full table scan")
            performance["suggestions"].append("Add WHERE clause for better performance")
        
        if parsed.get("has_join", False) and not parsed.get("has_where", False):
            performance["score"] -= 15
            performance["issues"].append("JOIN without WHERE - may be inefficient")
            performance["suggestions"].append("Add WHERE clause to filter before JOIN")
        
        if "ORDER BY" in sql_upper and not parsed.get("has_limit", False):
            performance["score"] -= 10
            performance["issues"].append("ORDER BY without LIMIT on large tables")
            performance["suggestions"].append("Consider adding LIMIT for large result sets")
        
        if parsed.get("has_subquery", False):
            performance["score"] -= 10
            performance["issues"].append("Subquery may be inefficient")
            performance["suggestions"].append("Consider using JOIN instead of subquery")
        
        if "DISTINCT" in sql_upper:
            performance["score"] -= 5
            performance["issues"].append("DISTINCT can be expensive on large datasets")
        
        # Categorize
        if performance["score"] >= 90:
            performance["category"] = "excellent"
            performance["description"] = "Query is well-optimized"
        elif performance["score"] >= 70:
            performance["category"] = "good"
            performance["description"] = "Query could be slightly optimized"
        elif performance["score"] >= 50:
            performance["category"] = "fair"
            performance["description"] = "Query may have performance issues"
        else:
            performance["category"] = "poor"
            performance["description"] = "Query has significant performance issues"
        
        return performance
    
    def _generate_warnings(self, risks: List[Dict], parsed: Dict) -> List[str]:
        """Generate human-readable warnings."""
        warnings = []
        
        for risk in risks:
            if risk["severity"] in ["critical", "high"]:
                warnings.append(f"⚠️ {risk['description']}: {risk['impact']}")
        
        query_type = parsed.get("query_type", "SELECT")
        if query_type in ["DELETE", "UPDATE", "DROP", "TRUNCATE"]:
            warnings.append(f"⚠️ This is a {query_type} operation - please review carefully")
        
        return warnings
    
    def _generate_suggestions(self, risks: List[Dict], parsed: Dict) -> List[str]:
        """Generate improvement suggestions."""
        suggestions = []
        
        for risk in risks:
            if "suggestion" in risk:
                suggestions.append(f"💡 {risk['suggestion']}")
        
        query_type = parsed.get("query_type", "SELECT")
        if query_type == "SELECT" and not parsed.get("has_limit", False):
            suggestions.append("💡 Consider adding LIMIT for large result sets")
        
        if not parsed.get("has_where", False) and query_type != "INSERT":
            suggestions.append("💡 Add WHERE clause to filter data")
        
        return suggestions
    
    def _calculate_risk_level(self, risks: List[Dict]) -> str:
        """Calculate overall risk level."""
        if not risks:
            return "low"
        
        for risk in risks:
            if risk.get("severity") == "critical":
                return "critical"
            if risk.get("severity") == "high":
                return "high"
            if risk.get("severity") == "medium":
                return "medium"
        
        return "low"
    
    def _fallback_analysis(self, sql: str) -> Dict[str, Any]:
        """Return fallback analysis."""
        return {
            "query_type": "UNKNOWN",
            "estimated_rows": 0,
            "has_where_clause": False,
            "has_limit": False,
            "has_join": False,
            "risks": [],
            "warnings": ["⚠️ Could not analyze query"],
            "suggestions": ["Please check the query syntax"],
            "performance_impact": {
                "score": 50,
                "category": "unknown",
                "description": "Unable to analyze",
                "issues": ["Query parsing failed"],
                "suggestions": ["Check query syntax"]
            },
            "risk_level": "unknown",
            "tables_affected": [],
        }