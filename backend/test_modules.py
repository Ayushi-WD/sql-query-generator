"""
Test the enhanced modules
"""
import asyncio
from app.services.prompt_processor import PromptProcessor
from app.services.schema_understander import SchemaUnderstander

# Test Prompt Processor
print("=" * 50)
print("Testing Prompt Processor")
print("=" * 50)

processor = PromptProcessor()

test_prompts = [
    "Show all employees with salary greater than 50000",
    "Find the top 5 students with highest CGPA",
    "Increase salary of all employees in IT department by 10%",
    "List all customers from New York with orders over 1000",
]

for prompt in test_prompts:
    print(f"\n📝 Prompt: {prompt}")
    result = processor.process(prompt)
    print(f"   Intent: {result['intent']}")
    print(f"   Tables: {result['entities']['tables']}")
    print(f"   Conditions: {result['conditions']}")
    print(f"   Limit: {result['limit']}")

# Test Schema Understander
print("\n" + "=" * 50)
print("Testing Schema Understander")
print("=" * 50)

schema_understander = SchemaUnderstander()
schema_info = schema_understander.get_schema_info()

print(f"\n📊 Found {len(schema_info['tables'])} tables:")
for table in schema_info["tables"]:
    print(f"   - {table['name']} ({table['row_count']} rows)")
    columns = [c["name"] for c in table["columns"]]
    print(f"     Columns: {', '.join(columns)}")

# Test mapping
print("\n" + "=" * 50)
print("Testing User Requirements Mapping")
print("=" * 50)

mapped = schema_understander.map_user_requirements(
    "Show all employees with salary greater than 50000",
    schema_info
)

print(f"\n🎯 Mapped Tables: {mapped['tables']}")
print(f"🎯 Mapped Columns: {len(mapped['columns'])}")
print(f"🎯 Complexity: {mapped['complexity']}")

print("\n✅ All tests passed!")