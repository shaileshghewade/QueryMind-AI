from sql_utils import validate_sql
import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = "gemini-3.1-flash-lite"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "openai/gpt-oss-20b"

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = "openrouter/free"

DATABASE_SCHEMA = """
Table: departments
Columns:
- department_id INTEGER PRIMARY KEY
- name TEXT
- location TEXT

Table: employees
Columns:
- employee_id INTEGER PRIMARY KEY
- name TEXT
- salary REAL
- job_role TEXT
- hire_date TEXT
- department_id INTEGER FOREIGN KEY

Table: projects
Columns:
- project_id INTEGER PRIMARY KEY
- name TEXT
- budget REAL
- department_id INTEGER FOREIGN KEY

Relationships:
- employees.department_id = departments.department_id
- projects.department_id = departments.department_id

Employee salaries are monthly amounts in INR.
Project budgets are in INR.
Dates use YYYY-MM-DD format.
"""
def build_prompt(question):
    return f"""
You are an expert SQLite query generator.

Database schema:
{DATABASE_SCHEMA}

Rules:
1. Generate only one SQLite SELECT query.
2. Use only the provided tables and columns.
3. Never generate INSERT, UPDATE, DELETE or DROP queries.
4. Use JOIN when relationships are required.
5. Return only valid JSON with the following structure:

{{
    "sql": "Generated SQL query",
    "explanation": "Simple explanation of the query"
}}

If the question cannot be answered using the database,
return null for sql and explain why.

User question:
{question}
"""


def call_gemini(prompt):
    if not GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent"
    )

    headers = {
        "x-goog-api-key": GEMINI_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseJsonSchema": {
                "type": "object",
                "properties": {
                    "sql": {
                        "type": ["string", "null"]
                    },
                    "explanation": {
                        "type": "string"
                    }
                },
                "required": ["sql", "explanation"]
            }
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    parts = data["candidates"][0]["content"]["parts"]

    return "".join(
        part.get("text", "")
        for part in parts
        if not part.get("thought", False)
    ).strip()

def call_groq(prompt):
    if not GROQ_API_KEY:
        raise ValueError("Groq API key is missing.")

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "response_format": {
            "type": "json_object"
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    return data["choices"][0]["message"]["content"]

def call_openrouter(prompt):
    if not OPENROUTER_API_KEY:
        raise ValueError("OpenRouter API key is missing.")

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "response_format": {
            "type": "json_object"
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    return data["choices"][0]["message"]["content"]

def parse_ai_response(response):
    data = json.loads(response)

    if not isinstance(data, dict):
        raise ValueError("Invalid AI response.")

    if "sql" not in data or "explanation" not in data:
        raise ValueError("Required fields are missing.")

    if data["sql"] is not None and not isinstance(data["sql"], str):
        raise ValueError("Invalid SQL format.")

    if not isinstance(data["explanation"], str):
        raise ValueError("Invalid explanation format.")

    return data

def generate_sql(question):
    if not question.strip():
        raise ValueError("Please enter a question.")

    prompt = build_prompt(question)

    providers = [
        ("Gemini", call_gemini),
        ("Groq", call_groq),
        ("OpenRouter", call_openrouter)
    ]

    for name, function in providers:
        try:
            response = function(prompt)
            result = parse_ai_response(response)

            sql = result["sql"]

            if sql is not None:
                if len(sql) > 10000 or not validate_sql(sql):
                    raise ValueError("Invalid generated SQL.")

            result["provider"] = name

            return result

        except (
            requests.exceptions.RequestException,
            ValueError,
            KeyError,
            IndexError,
            TypeError
        ):
            print(f"{name} failed. Trying next provider.")

    raise RuntimeError("All AI providers failed.")


if __name__ == "__main__":
    from sql_utils import execute_query

    question = input("Enter your question: ")

    try:
        result = generate_sql(question)

        print("\nProvider:", result["provider"])

        print("\nGenerated SQL:")
        print(result["sql"])

        print("\nExplanation:")
        print(result["explanation"])

        if result["sql"] is not None:
            data = execute_query(result["sql"])

            print("\nQuery Results:")
            print(data)

    except Exception as error:
        print("Error:", error)