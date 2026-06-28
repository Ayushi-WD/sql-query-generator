#  SQL Query Generator

**AI-Powered SQL Query Generator using FastAPI and React**

Convert natural language to SQL instantly with AI. This application understands plain English queries and generates optimized SQL with multiple alternatives, explanations, and impact analysis.

---

##  Features

-  **AI-Powered SQL Generation** - Uses Google Gemini AI to convert natural language to SQL
-  **Multiple Query Alternatives** - Get 3 different approaches for each query
-  **Query Explanations** - Understand what each query does in plain English
-  **Impact Analysis** - Estimate rows affected and detect risks
-  **Query Validation** - Syntax checking with optimization suggestions
-  **Safe Execution** - Execute queries with transaction support and history tracking
-  **Modern UI** - Beautiful React frontend with TailwindCSS

---

##  Tech Stack

### Backend
- Python 3.10+
- FastAPI
- SQLAlchemy
- Google Gemini AI
- SQLite/PostgreSQL/MySQL

### Frontend
- React 18
- TypeScript
- TailwindCSS
- Axios
- React Router

---

##  Quick Start

### Prerequisites
- Python 3.10+
- Node.js 16+
- Google Gemini API Key

### Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file with your Gemini API key
echo "GEMINI_API_KEY=your-api-key-here" > .env

# Run the server
python run.py
Frontend Setup
bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start the development server
npm start
Seed Sample Data
bash
cd backend
python seed_data.py
Access the Application
Frontend: http://localhost:3000

Backend API: http://localhost:8000

API Docs: http://localhost:8000/docs

 Usage Examples
Basic Query
text
Input: "Show all employees with salary greater than 50000"
Output: SELECT * FROM employees WHERE salary > 50000;
JOIN Query
text
Input: "Show all employees and their department names including those without departments"
Output: SELECT e.name, d.name FROM employees e LEFT JOIN departments d ON e.department = d.name;
Aggregation
text
Input: "Count total number of employees in each department"
Output: SELECT department, COUNT(*) FROM employees GROUP BY department;
 Project Structure
text
sql-query-generator/
├── backend/
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── core/         # Core configuration
│   │   ├── models/       # Database models
│   │   ├── services/     # Business logic (7 modules)
│   │   └── utils/        # Utilities
│   ├── logs/
│   ├── venv/
│   ├── .env
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   ├── services/     # API services
│   │   └── types/        # TypeScript types
│   ├── public/
│   ├── package.json
│   └── tailwind.config.js
├── docker/
├── README.md
└── .gitignore
 7 Core Modules
Module	Description
1. Prompt Processor	Process and understand natural language
2. Schema Understander	Map requests to database schema
3. AI Query Generator	Generate SQL using Gemini AI
4. Explanation Engine	Explain queries in plain English
5. Impact Analyzer	Estimate rows and detect risks
6. Query Validator	Validate syntax and suggest optimizations
7. Query Executor	Safe execution with history tracking
 Security Features
✅ Parameterized queries (SQL injection prevention)

✅ Dangerous operation blocking (DROP, TRUNCATE)

✅ Query validation before execution

✅ CORS configuration

✅ Rate limiting

