"""
Query Validator - Module 6
Validates SQL syntax, detects errors, suggests optimizations
"""
import re
from typing import Dict, List, Any, Optional
from app.utils.logging import logger

try:
    import sqlparse
    SQLPARSE_AVAILABLE = True
except ImportError:
    SQLPARSE_AVAILABLE = False
    logger.warning("⚠️ sqlparse not installed. Run: pip install sqlparse")


class QueryValidator:
    """Validate SQL queries and suggest optimizations."""
    
    def __init__(self):
        logger.info("QueryValidator initialized")
    
    def validate(self, sql_query: str, database_type: str = "postgresql") -> Dict[str, Any]:
        """
        Validate SQL query syntax and suggest optimizations.
        
        Args:
            sql_query: The SQL query to validate
            database_type: Database type (postgresql, mysql)
            
        Returns:
            Dict with validation results
        """
        try:
            logger.info(f"🔍 Validating query: {sql_query[:100]}...")
            
            errors = []
            warnings = []
            suggestions = []
            
            # Check if query is empty
            if not sql_query or not sql_query.strip():
                errors.append("Query is empty")
                return self._build_response(False, errors, warnings, suggestions)
            
            # Check for basic SQL keywords
            sql_upper = sql_query.upper()
            keywords = ["SELECT", "INSERT", "UPDATE", "DELETE", "DROP", "CREATE", "ALTER"]
            has_keyword = any(kw in sql_upper for kw in keywords)
            
            if not has_keyword:
                warnings.append("Query doesn't contain common SQL keywords")
                suggestions.append("Add a SQL keyword (SELECT, INSERT, UPDATE, etc.)")
            
            # Validate with sqlparse if available
            if SQLPARSE_AVAILABLE:
                sqlparse_result = self._validate_with_sqlparse(sql_query, database_type)
                errors.extend(sqlparse_result.get("errors", []))
                warnings.extend(sqlparse_result.get("warnings", []))
                suggestions.extend(sqlparse_result.get("suggestions", []))
            
            # Manual validation checks
            manual_result = self._manual_validation(sql_query)
            errors.extend(manual_result.get("errors", []))
            warnings.extend(manual_result.get("warnings", []))
            suggestions.extend(manual_result.get("suggestions", []))
            
            # Check for common issues
            common_issues = self._check_common_issues(sql_query)
            warnings.extend(common_issues.get("warnings", []))
            suggestions.extend(common_issues.get("suggestions", []))
            
            # Determine if valid
            is_valid = len(errors) == 0
            
            return self._build_response(is_valid, errors, warnings, suggestions)
            
        except Exception as e:
            logger.error(f"Error validating query: {e}")
            return self._build_response(
                False,
                [f"Validation error: {str(e)}"],
                [],
                ["Please check query syntax"]
            )
    
    def _validate_with_sqlparse(self, sql: str, database_type: str) -> Dict[str, Any]:
        """Validate using sqlparse library."""
        result = {"errors": [], "warnings": [], "suggestions": []}
        
        try:
            # Parse the SQL
            parsed = sqlparse.parse(sql)
            
            if not parsed:
                result["errors"].append("Could not parse SQL query")
                return result
            
            # Check each statement
            for statement in parsed:
                # Check if it's a valid statement
                if not statement.tokens:
                    result["errors"].append("Empty statement found")
                    continue
                
                # Check for incomplete statements
                sql_str = str(statement).strip()
                if sql_str and not sql_str.endswith(';'):
                    result["warnings"].append("Statement missing semicolon")
                    result["suggestions"].append("Add semicolon at the end")
                
                # Check for potential issues
                token_types = [t.ttype for t in statement.tokens if t.ttype]
                
                # Check if there's a SELECT without FROM
                if "SELECT" in sql.upper() and "FROM" not in sql.upper():
                    result["errors"].append("SELECT statement without FROM clause")
                    result["suggestions"].append("Add FROM clause with table name")
                
                # Check for SELECT *
                if "SELECT *" in sql.upper() or "SELECT*" in sql.upper():
                    result["warnings"].append("Using SELECT * may be inefficient")
                    result["suggestions"].append("Specify only the columns you need")
            
        except Exception as e:
            result["errors"].append(f"SQL parsing error: {str(e)}")
        
        return result
    
    def _manual_validation(self, sql: str) -> Dict[str, Any]:
        """Manual validation checks."""
        sql_upper = sql.upper()
        result = {"errors": [], "warnings": [], "suggestions": []}
        
        # Check for unmatched parentheses
        open_parens = sql.count('(')
        close_parens = sql.count(')')
        if open_parens != close_parens:
            result["errors"].append(f"Unmatched parentheses: {open_parens} opening, {close_parens} closing")
            result["suggestions"].append("Check parentheses balance")
        
        # Check for empty WHERE clause
        if "WHERE" in sql_upper and "WHERE" + " " in sql_upper:
            where_match = re.search(r'WHERE\s+([^;]+)', sql, re.IGNORECASE)
            if where_match:
                where_clause = where_match.group(1).strip()
                if not where_clause or where_clause == '':
                    result["errors"].append("WHERE clause is empty")
                    result["suggestions"].append("Add condition after WHERE")
        
        # Check for LIKE without wildcard
        like_match = re.search(r'LIKE\s+[\'"]', sql, re.IGNORECASE)
        if like_match:
            # Check if wildcard is used
            if '%' not in sql and '_' not in sql:
                result["warnings"].append("LIKE without wildcard may not return expected results")
                result["suggestions"].append("Use % for wildcard in LIKE pattern")
        
        # Check for potential SQL injection patterns (for security)
        if "' OR '1'='1" in sql or "\" OR \"1\"=\"1" in sql:
            result["warnings"].append("Potential SQL injection pattern detected")
            result["suggestions"].append("Use parameterized queries instead")
        
        # Check for missing table alias when using JOIN
        if "JOIN" in sql_upper and "ON" in sql_upper:
            # Check if table has alias
            join_match = re.search(r'JOIN\s+(\w+)\s+', sql, re.IGNORECASE)
            if join_match:
                table = join_match.group(1)
                # Check if alias follows (simple check)
                if not re.search(rf'JOIN\s+{table}\s+\w+', sql, re.IGNORECASE):
                    result["suggestions"].append(f"Consider adding alias for table '{table}' in JOIN")
        
        return result
    
    def _check_common_issues(self, sql: str) -> Dict[str, Any]:
        """Check for common SQL issues."""
        sql_upper = sql.upper()
        result = {"warnings": [], "suggestions": []}
        
        # Check for ORDER BY without LIMIT
        if "ORDER BY" in sql_upper and "LIMIT" not in sql_upper:
            if "SELECT" in sql_upper:
                result["warnings"].append("ORDER BY without LIMIT may return many rows")
                result["suggestions"].append("Add LIMIT to restrict result size")
        
        # Check for multiple JOINs
        join_count = sql_upper.count("JOIN")
        if join_count > 2:
            result["warnings"].append(f"Multiple joins ({join_count}) may affect performance")
            result["suggestions"].append("Consider simplifying query or adding indexes")
        
        # Check for DISTINCT with many columns
        if "DISTINCT" in sql_upper:
            result["warnings"].append("DISTINCT may be expensive on large datasets")
            result["suggestions"].append("Ensure DISTINCT is necessary")
        
        # Check for UPDATE without WHERE
        if "UPDATE" in sql_upper and "WHERE" not in sql_upper:
            result["warnings"].append("UPDATE without WHERE affects ALL rows")
            result["suggestions"].append("Add WHERE clause to limit updates")
        
        # Check for DELETE without WHERE
        if "DELETE" in sql_upper and "WHERE" not in sql_upper:
            result["warnings"].append("DELETE without WHERE affects ALL rows")
            result["suggestions"].append("Add WHERE clause to limit deletions")
        
        # Check for SELECT without WHERE on large operations
        if "SELECT" in sql_upper and "WHERE" not in sql_upper and "LIMIT" not in sql_upper:
            if "JOIN" not in sql_upper:
                result["warnings"].append("SELECT without WHERE may return all rows")
                result["suggestions"].append("Add WHERE clause or LIMIT")
        
        # Check for IN with many values
        in_match = re.search(r'IN\s*\(([^)]+)\)', sql, re.IGNORECASE)
        if in_match:
            values = in_match.group(1)
            if values.count(',') > 20:
                result["warnings"].append("IN clause has many values (>20)")
                result["suggestions"].append("Consider using a JOIN or temporary table")
        
        return result
    
    def _build_response(self, is_valid: bool, errors: List[str], warnings: List[str], suggestions: List[str]) -> Dict[str, Any]:
        """Build the validation response."""
        return {
            "is_valid": is_valid,
            "errors": errors,
            "warnings": warnings,
            "suggestions": suggestions,
            "summary": self._get_summary(is_valid, errors, warnings)
        }
    
    def _get_summary(self, is_valid: bool, errors: List[str], warnings: List[str]) -> str:
        """Generate a summary of validation results."""
        if not is_valid:
            return f"❌ Invalid query: {len(errors)} error(s) found"
        elif warnings:
            return f"⚠️ Valid with warnings: {len(warnings)} warning(s)"
        else:
            return "✅ Query is valid"