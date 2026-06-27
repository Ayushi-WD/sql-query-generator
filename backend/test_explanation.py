"""
Test Explanation Engine (Async)
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.explanation_engine import ExplanationEngine

async def test():
    print("\n" + "="*60)
    print("🧪 Testing Explanation Engine")
    print("="*60)
    
    engine = ExplanationEngine()
    
    test_queries = [
        "SELECT * FROM employees WHERE salary > 50000;",
        "SELECT id, name, salary FROM employees ORDER BY salary DESC LIMIT 10;",
        "SELECT e.name, d.name as dept_name FROM employees e JOIN departments d ON e.department = d.name;",
        "UPDATE employees SET salary = salary * 1.10 WHERE department = 'IT';",
        "DELETE FROM employees WHERE id = 1;",
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        print("-"*40)
        
        result = await engine.explain(query)
        
        print(f"📖 Simple Explanation: {result['simple_explanation']}")
        print(f"📖 Detailed Explanation: {result['detailed_explanation']}")
        print(f"📊 Query Type: {result['query_type']}")
        print(f"📊 Complexity: {result['complexity']}")
        print(f"📋 Tables: {', '.join(result['tables']) if result['tables'] else 'None'}")
        print(f"📋 Conditions: {', '.join(result['conditions']) if result['conditions'] else 'None'}")
        print(f"⚙️ Operations: {', '.join(result['operations']) if result['operations'] else 'None'}")
        print("-"*40)

if __name__ == "__main__":
    asyncio.run(test())