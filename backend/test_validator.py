"""
Test Query Validator
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.query_validator import QueryValidator

def test():
    print("\n" + "="*60)
    print("🧪 Testing Query Validator")
    print("="*60)
    
    validator = QueryValidator()
    
    test_queries = [
        "SELECT * FROM employees WHERE salary > 50000;",
        "SELECT * FROM employees;",
        "UPDATE employees SET salary = salary * 1.10;",
        "DELETE FROM employees;",
        "SELECT name, department FROM employees;",
        "SELECT * FROM employees ORDER BY salary;",
        "SELECT * FROM employees JOIN departments ON employees.dept_id = departments.id;",
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        print("-"*40)
        
        result = validator.validate(query)
        
        print(f"✅ Valid: {result['is_valid']}")
        print(f"📊 Summary: {result['summary']}")
        
        if result['warnings']:
            print("\n⚠️ Warnings:")
            for w in result['warnings']:
                print(f"   {w}")
        
        if result['suggestions']:
            print("\n💡 Suggestions:")
            for s in result['suggestions']:
                print(f"   {s}")
        
        if result['errors']:
            print("\n❌ Errors:")
            for e in result['errors']:
                print(f"   {e}")
        
        print("-"*40)

if __name__ == "__main__":
    test()