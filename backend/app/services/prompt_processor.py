"""
Enhanced Prompt Processor with better NLP
"""
import re
from typing import Dict, Any, List, Optional
from app.utils.logging import logger


class PromptProcessor:
    """Enhanced prompt processor with better entity extraction."""
    
    def __init__(self):
        # Intent patterns
        self.intent_patterns = {
            "select": r"\b(?:show|get|find|list|fetch|select|retrieve|display|view|search|return|give me|tell me)\b",
            "insert": r"\b(?:add|insert|create|new|enter|put|register|save)\b",
            "update": r"\b(?:update|modify|change|set|alter|edit|adjust|increase|decrease)\b",
            "delete": r"\b(?:delete|remove|drop|clear|erase|destroy|purge)\b",
        }
        
        # SQL keyword mapping
        self.sql_keywords = {
            "select": ["select", "from", "where", "join", "group by", "having", "order by"],
            "insert": ["insert into", "values"],
            "update": ["update", "set"],
            "delete": ["delete from"],
        }
        
        # Common table names
        self.common_tables = [
            "employee", "employees",
            "student", "students",
            "customer", "customers",
            "product", "products",
            "order", "orders",
            "department", "departments",
            "user", "users",
            "project", "projects",
            "task", "tasks",
            "invoice", "invoices",
        ]
        
        # Aggregation keywords
        self.aggregations = {
            "count": ["count", "number of", "how many"],
            "sum": ["sum", "total", "add"],
            "avg": ["avg", "average", "mean"],
            "max": ["max", "maximum", "highest", "most"],
            "min": ["min", "minimum", "lowest", "least"],
        }
    
    def process(self, prompt: str) -> Dict[str, Any]:
        """
        Process and analyze the natural language prompt.
        """
        logger.info(f"📝 Processing: {prompt[:100]}...")
        
        # Clean the prompt
        cleaned = self._clean_prompt(prompt)
        
        # Detect intent
        intent = self._detect_intent(cleaned)
        
        # Extract all entities
        entities = self._extract_entities(cleaned)
        
        # Detect conditions
        conditions = self._extract_conditions(cleaned)
        
        # Detect aggregations
        aggregations = self._detect_aggregations(cleaned)
        
        # Detect sorting
        sorting = self._detect_sorting(cleaned)
        
        # Detect limits
        limit = self._detect_limit(cleaned)
        
        result = {
            "original": prompt,
            "cleaned": cleaned,
            "intent": intent,
            "entities": entities,
            "conditions": conditions,
            "aggregations": aggregations,
            "sorting": sorting,
            "limit": limit,
            "confidence": 0.85,  # Placeholder for confidence score
        }
        
        logger.info(f"✅ Intent: {intent}, Tables: {entities['tables']}")
        return result
    
    def _clean_prompt(self, prompt: str) -> str:
        """Clean and normalize the prompt."""
        # Convert to lowercase
        cleaned = prompt.lower()
        
        # Remove extra whitespace
        cleaned = " ".join(cleaned.split())
        
        # Remove special characters (keep meaningful ones)
        cleaned = re.sub(r"[^\w\s.,;:?!()%$@+-]", " ", cleaned)
        
        return cleaned.strip()
    
    def _detect_intent(self, prompt: str) -> str:
        """Detect the intent of the query."""
        for intent, pattern in self.intent_patterns.items():
            if re.search(pattern, prompt, re.IGNORECASE):
                # Double-check with SQL keywords
                if intent == "select" and any(kw in prompt for kw in self.sql_keywords["select"]):
                    return "select"
                elif intent == "insert" and any(kw in prompt for kw in self.sql_keywords["insert"]):
                    return "insert"
                elif intent == "update" and any(kw in prompt for kw in self.sql_keywords["update"]):
                    return "update"
                elif intent == "delete" and any(kw in prompt for kw in self.sql_keywords["delete"]):
                    return "delete"
                return intent
        
        return "select"  # Default
    
    def _extract_entities(self, prompt: str) -> Dict[str, Any]:
        """Extract tables, columns, and other entities."""
        entities = {
            "tables": [],
            "columns": [],
            "values": [],
            "joins": [],
        }
        
        # Extract table names (common patterns)
        for table in self.common_tables:
            if table.lower() in prompt.lower():
                entities["tables"].append(table)
        
        # Extract table from patterns
        table_patterns = [
            r"from\s+(\w+)",
            r"into\s+(\w+)",
            r"update\s+(\w+)",
            r"join\s+(\w+)",
            r"table\s+(\w+)",
        ]
        
        for pattern in table_patterns:
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            entities["tables"].extend(matches)
        
        # Remove duplicates
        entities["tables"] = list(set(entities["tables"]))
        
        # Extract column names (common patterns)
        column_patterns = [
            r"by\s+(\w+)",
            r"order\s+by\s+(\w+)",
            r"group\s+by\s+(\w+)",
            r"where\s+(\w+)\s*(?:>|<|=|>=|<=|!=)",
            r"set\s+(\w+)\s*=",
        ]
        
        for pattern in column_patterns:
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            entities["columns"].extend(matches)
        
        # Remove duplicates
        entities["columns"] = list(set(entities["columns"]))
        
        return entities
    
    def _extract_conditions(self, prompt: str) -> List[Dict[str, Any]]:
        """Extract WHERE conditions from the prompt."""
        conditions = []
        
        # Pattern: column > value, column = value, etc.
        condition_pattern = r"(\w+)\s*(>|<|=|>=|<=|!=|like)\s*([\w\s]+?)(?:\s+and|\s+or|$)"
        
        matches = re.findall(condition_pattern, prompt, re.IGNORECASE)
        
        for match in matches:
            column, operator, value = match
            conditions.append({
                "column": column.strip(),
                "operator": operator.strip(),
                "value": value.strip()
            })
        
        return conditions
    
    def _detect_aggregations(self, prompt: str) -> List[str]:
        """Detect aggregation functions needed."""
        aggregations = []
        
        for agg_type, keywords in self.aggregations.items():
            for keyword in keywords:
                if keyword in prompt.lower():
                    aggregations.append(agg_type)
                    break
        
        return aggregations
    
    def _detect_sorting(self, prompt: str) -> Optional[Dict[str, str]]:
        """Detect ORDER BY requirements."""
        sorting = None
        
        # Order by pattern
        order_pattern = r"order\s+by\s+(\w+)\s*(asc|desc)?"
        match = re.search(order_pattern, prompt, re.IGNORECASE)
        
        if match:
            column = match.group(1)
            direction = match.group(2) if match.group(2) else "asc"
            sorting = {
                "column": column,
                "direction": direction
            }
        
        # Top/N pattern (implies sorting)
        top_pattern = r"(?:top|highest|lowest|most|least)\s+(\d+)\s+(\w+)"
        match = re.search(top_pattern, prompt, re.IGNORECASE)
        if match and not sorting:
            count = int(match.group(1))
            column = match.group(2)
            sorting = {
                "column": column,
                "direction": "desc",  # Top implies descending
                "limit": count
            }
        
        return sorting
    
    def _detect_limit(self, prompt: str) -> Optional[int]:
        """Detect LIMIT clause."""
        # Direct limit
        limit_pattern = r"limit\s+(\d+)"
        match = re.search(limit_pattern, prompt, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        # Top pattern
        top_pattern = r"top\s+(\d+)"
        match = re.search(top_pattern, prompt, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        # "first X" pattern
        first_pattern = r"first\s+(\d+)"
        match = re.search(first_pattern, prompt, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        return None