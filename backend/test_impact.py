"""
Test Impact Analyzer
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.impact_analyzer import ImpactAnalyzer

def test():
    print("\n" + "="*60)
    print("🧪 Testing Impact Analyzer")
    print("="*60)
    
    analyzer = ImpactAnalyzer()
    
    test_queries = [
        "SELECT * FROM employees WHERE salary > 50000;",
        "SELECT * FROM employees;",  # No WHERE
        "DELETE FROM employees WHERE id = 1;",
        "DELETE FROM employees;",  # Dangerous - no WHERE
        "UPDATE employees SET salary = salary * 1.10 WHERE department = 'IT';",
        "UPDATE employees SET salary = salary * 1.10;",  # Dangerous - no WHERE
        "DROP TABLE employees;",  # Very dangerous
        "SELECT e.name, d.name FROM employees e JOIN departments d ON e.department = d.name;",
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        print("-"*50)
        
        result = analyzer.analyze(query)
        
        print(f"📊 Query Type: {result['query_type']}")
        print(f"📊 Estimated Rows: {result['estimated_rows']}")
        print(f"🔴 Risk Level: {result['risk_level'].upper()}")
        print(f"⚠️ Has WHERE: {result['has_where_clause']}")
        print(f"📋 Tables: {', '.join(result['tables_affected']) if result['tables_affected'] else 'None'}")
        
        if result['warnings']:
            print("\n⚠️ Warnings:")
            for warning in result['warnings']:
                print(f"   {warning}")
        
        if result['suggestions']:
            print("\n💡 Suggestions:")
            for suggestion in result['suggestions']:
                print(f"   {suggestion}")
        
        if result['risks']:
            print("\n🔴 Risks Found:")
            for risk in result['risks']:
                print(f"   [{risk['severity'].upper()}] {risk['description']}")
                print(f"      Impact: {risk['impact']}")
        
        print("-"*50)

if __name__ == "__main__":
    test()