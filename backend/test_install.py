"""
Quick verification script for SQL Query Generator setup
Run: python test_install.py
"""

import sys
print(f"🐍 Python version: {sys.version}\n")

packages = {
    "fastapi": "fastapi",
    "uvicorn": "uvicorn",
    "sqlalchemy": "sqlalchemy",
    "pymysql": "pymysql", 
    "psycopg2": "psycopg2",
    "google.generativeai": "google.generativeai",
    "openai": "openai",
    "sqlparse": "sqlparse",
    "dotenv": "dotenv",
    "pydantic": "pydantic",
    "loguru": "loguru",
}

all_ok = True
for name, import_name in packages.items():
    try:
        __import__(import_name)
        print(f"✅ {name}")
    except ImportError as e:
        print(f"❌ {name}: {e}")
        all_ok = False

if all_ok:
    print("\n🎉 All packages installed successfully!")
    print("🚀 Ready to build the SQL Query Generator!")
else:
    print("\n⚠️ Some packages are missing. Please install them.")