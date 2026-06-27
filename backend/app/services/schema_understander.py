"""
Enhanced Schema Understander with better mapping and relationships
"""
from typing import Dict, List, Optional, Any
from app.utils.logging import logger


class SchemaUnderstander:
    """Enhanced schema understander with intelligent mapping."""
    
    def __init__(self, db=None):
        self.db = db
        self.schema_cache = {}
        self.table_aliases = {
            "employee": "employees",
            "staff": "employees",
            "worker": "employees",
            "student": "students",
            "pupil": "students",
            "customer": "customers",
            "client": "customers",
            "product": "products",
            "item": "products",
            "order": "orders",
            "purchase": "orders",
            "department": "departments",
            "dept": "departments",
        }
        self.column_aliases = {
            "salary": "salary",
            "pay": "salary",
            "wage": "salary",
            "name": "name",
            "full_name": "name",
            "employee_name": "name",
            "id": "id",
            "identifier": "id",
            "department": "department",
            "dept": "department",
            "position": "position",
            "role": "position",
            "job": "position",
            "cgpa": "cgpa",
            "gpa": "cgpa",
            "grade": "cgpa",
            "location": "location",
            "address": "location",
            "manager": "manager_id",
            "reports_to": "manager_id",
        }
    
    def get_schema_info(self, database_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get schema information with caching.
        """
        cache_key = database_id or "default"
        
        if cache_key in self.schema_cache:
            logger.info(f"📦 Using cached schema")
            return self.schema_cache[cache_key]
        
        # Try to get real schema, fallback to sample
        schema_info = self._get_sample_schema()
        self.schema_cache[cache_key] = schema_info
        logger.info(f"✅ Schema loaded: {len(schema_info['tables'])} tables, {len(schema_info.get('relationships', []))} relationships")
        return schema_info
    
    def _get_sample_schema(self) -> Dict[str, Any]:
        """Return enhanced sample schema with proper relationships."""
        return {
            "tables": [
                {
                    "name": "employees",
                    "description": "Employee information and records. Each employee belongs to a department.",
                    "columns": [
                        {"name": "id", "type": "INTEGER", "primary_key": True, "nullable": False},
                        {"name": "name", "type": "VARCHAR(100)", "nullable": False},
                        {"name": "salary", "type": "DECIMAL(10,2)", "nullable": False},
                        {"name": "department", "type": "VARCHAR(50)", "nullable": False, "description": "Department name that references departments.name"},
                        {"name": "position", "type": "VARCHAR(50)", "nullable": True},
                        {"name": "hire_date", "type": "DATE", "nullable": True},
                        {"name": "manager_id", "type": "INTEGER", "nullable": True},
                    ],
                    "row_count": 1000,
                    "primary_key": "id",
                },
                {
                    "name": "departments",
                    "description": "Department information. Each department has a unique name.",
                    "columns": [
                        {"name": "id", "type": "INTEGER", "primary_key": True, "nullable": False},
                        {"name": "name", "type": "VARCHAR(50)", "nullable": False, "description": "Unique department name"},
                        {"name": "location", "type": "VARCHAR(100)", "nullable": True},
                        {"name": "budget", "type": "DECIMAL(15,2)", "nullable": True},
                        {"name": "head_id", "type": "INTEGER", "nullable": True},
                    ],
                    "row_count": 50,
                    "primary_key": "id",
                },
                {
                    "name": "students",
                    "description": "Student academic records",
                    "columns": [
                        {"name": "id", "type": "INTEGER", "primary_key": True, "nullable": False},
                        {"name": "name", "type": "VARCHAR(100)", "nullable": False},
                        {"name": "cgpa", "type": "DECIMAL(3,2)", "nullable": False},
                        {"name": "department", "type": "VARCHAR(50)", "nullable": False},
                        {"name": "year", "type": "INTEGER", "nullable": True},
                    ],
                    "row_count": 500,
                    "primary_key": "id",
                },
                {
                    "name": "projects",
                    "description": "Project information. Projects belong to departments.",
                    "columns": [
                        {"name": "id", "type": "INTEGER", "primary_key": True, "nullable": False},
                        {"name": "name", "type": "VARCHAR(100)", "nullable": False},
                        {"name": "department_id", "type": "INTEGER", "nullable": False, "description": "References departments.id"},
                        {"name": "budget", "type": "DECIMAL(15,2)", "nullable": True},
                        {"name": "status", "type": "VARCHAR(20)", "nullable": True},
                        {"name": "start_date", "type": "DATE", "nullable": True},
                        {"name": "end_date", "type": "DATE", "nullable": True},
                    ],
                    "row_count": 200,
                    "primary_key": "id",
                }
            ],
            "relationships": [
                {
                    "from_table": "employees",
                    "from_column": "department",
                    "to_table": "departments",
                    "to_column": "name",
                    "type": "foreign_key",
                    "description": "Employees belong to a department"
                },
                {
                    "from_table": "employees",
                    "from_column": "manager_id",
                    "to_table": "employees",
                    "to_column": "id",
                    "type": "self_reference",
                    "description": "Employees report to a manager"
                },
                {
                    "from_table": "projects",
                    "from_column": "department_id",
                    "to_table": "departments",
                    "to_column": "id",
                    "type": "foreign_key",
                    "description": "Projects are managed by a department"
                },
                {
                    "from_table": "departments",
                    "from_column": "head_id",
                    "to_table": "employees",
                    "to_column": "id",
                    "type": "foreign_key",
                    "description": "Department head is an employee"
                }
            ],
            "primary_keys": {
                "employees": "id",
                "students": "id",
                "departments": "id",
                "projects": "id"
            }
        }
    
    def map_user_requirements(self, prompt: str, schema_info: Dict) -> Dict:
        """
        Enhanced mapping of user requirements to database entities.
        """
        prompt_lower = prompt.lower()
        
        # Find matching tables with alias resolution
        tables = []
        for table in schema_info["tables"]:
            table_name = table["name"]
            table_name_lower = table_name.lower()
            
            # Direct match
            if table_name_lower in prompt_lower:
                tables.append(table_name)
            # Alias match
            for alias, actual in self.table_aliases.items():
                if alias in prompt_lower and actual == table_name:
                    tables.append(table_name)
        
        # Find matching columns
        columns = []
        for table in schema_info["tables"]:
            for column in table["columns"]:
                col_name = column["name"].lower()
                col_type = column["type"]
                
                # Direct match
                if col_name in prompt_lower:
                    columns.append({
                        "table": table["name"],
                        "column": column["name"],
                        "type": col_type,
                        "match_type": "direct"
                    })
                # Alias match
                for alias, actual in self.column_aliases.items():
                    if alias in prompt_lower and actual == column["name"]:
                        columns.append({
                            "table": table["name"],
                            "column": column["name"],
                            "type": col_type,
                            "match_type": "alias"
                        })
        
        # Find relevant relationships
        relationships = []
        for rel in schema_info.get("relationships", []):
            if rel["from_table"] in tables or rel["to_table"] in tables:
                relationships.append(rel)
        
        # Detect if query needs JOIN
        needs_join = False
        if len(tables) > 1:
            needs_join = True
        if "join" in prompt_lower:
            needs_join = True
        if "department" in prompt_lower and "employees" in prompt_lower:
            needs_join = True
        if "manager" in prompt_lower and "employees" in prompt_lower:
            needs_join = True
        if "project" in prompt_lower and "department" in prompt_lower:
            needs_join = True
        
        # Detect if LEFT JOIN is needed
        needs_left_join = False
        if "including" in prompt_lower and "without" in prompt_lower:
            needs_left_join = True
        if "all" in prompt_lower and "even if" in prompt_lower:
            needs_left_join = True
        if "regardless" in prompt_lower:
            needs_left_join = True
        
        # Determine query complexity
        complexity = "simple"
        if needs_join or len(tables) > 1:
            complexity = "complex"
        if any(agg in prompt_lower for agg in ["count", "sum", "avg", "average", "total"]):
            complexity = "complex"
        if "group" in prompt_lower:
            complexity = "complex"
        if "having" in prompt_lower:
            complexity = "complex"
        
        return {
            "tables": list(set(tables)),  # Remove duplicates
            "columns": columns,
            "relationships": relationships,
            "complexity": complexity,
            "all_tables": [t["name"] for t in schema_info["tables"]],
            "suggested_joins": self._suggest_joins(tables, schema_info),
            "needs_join": needs_join,
            "needs_left_join": needs_left_join,
        }
    
    def _suggest_joins(self, tables: List[str], schema_info: Dict) -> List[Dict]:
        """Suggest joins between tables."""
        suggested = []
        relationships = schema_info.get("relationships", [])
        
        for rel in relationships:
            if rel["from_table"] in tables and rel["to_table"] in tables:
                join_type = "LEFT JOIN" if any(t in tables for t in ["employees", "departments"]) else "INNER JOIN"
                suggested.append({
                    "from": rel["from_table"],
                    "from_column": rel["from_column"],
                    "to": rel["to_table"],
                    "to_column": rel["to_column"],
                    "type": join_type,
                    "description": rel.get("description", "")
                })
        
        return suggested
    
    def validate_schema(self, schema_info: Dict) -> bool:
        """Validate if schema is valid."""
        if not schema_info or "tables" not in schema_info:
            return False
        
        for table in schema_info["tables"]:
            if "name" not in table or "columns" not in table:
                return False
            for column in table["columns"]:
                if "name" not in column:
                    return False
        
        return True
    
    def get_table_info(self, table_name: str, schema_info: Dict) -> Optional[Dict]:
        """Get specific table information."""
        for table in schema_info.get("tables", []):
            if table["name"].lower() == table_name.lower():
                return table
        return None
    
    def get_relationship_path(self, from_table: str, to_table: str, schema_info: Dict) -> List[Dict]:
        """Get relationship path between two tables."""
        relationships = schema_info.get("relationships", [])
        path = []
        
        for rel in relationships:
            if rel["from_table"] == from_table and rel["to_table"] == to_table:
                path.append(rel)
            elif rel["to_table"] == from_table and rel["from_table"] == to_table:
                path.append(rel)
        
        return path