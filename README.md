# Gemini SQL Assistant

A Python command-line application that uses the Google Gemini API to convert natural-language questions into safe, structured and readable SQLite queries.

The project is designed as a portfolio project for an aspiring Data Engineer learning Generative AI and Gemini API development.

## Features

- Converts natural-language questions into SQLite queries
- Uses Google Gemini through the Google GenAI Python SDK
- Produces structured responses using Pydantic
- Formats SQL automatically using `sqlparse`
- Allows only read-only `SELECT` and `WITH` queries
- Blocks destructive SQL commands
- Validates user input before calling Gemini
- Handles Gemini API and JSON-response errors
- Includes automated tests with `pytest`
- Stores the API key securely in a `.env` file

## Example

User request:

```text
Show the five customers who spent the most money.
```

Generated SQL:

```sql
SELECT c.customer_id,
       c.first_name,
       c.last_name,
       SUM(o.total_amount) AS total_spent
FROM customers AS c
JOIN orders AS o
  ON c.customer_id = o.customer_id
GROUP BY c.customer_id,
         c.first_name,
         c.last_name
ORDER BY total_spent DESC
LIMIT 5;
```

## Project Structure

```text
gemini-sql-assistant/
├── app.py
├── database_schema.py
├── validators.py
├── test_validators.py
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

The `.env` file is excluded from Git and must never be uploaded.

## Technologies

- Python 3.10+
- Google Gemini API
- Google GenAI SDK
- Pydantic
- sqlparse
- pytest
- python-dotenv

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/gemini-sql-assistant.git
cd gemini-sql-assistant
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Create a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the API key

Create a `.env` file in the project folder:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/api-keys).

Never commit or share the `.env` file.

## Run the Application

```bash
python app.py
```

Example request:

```text
Show all customers from Chicago.
```

Enter `exit` to close the application.

## Run Automated Tests

```bash
python -m pytest -v
```

Expected result:

```text
11 passed
```

The tests run locally and do not consume Gemini API quota.

## Safety

The application uses two safety layers:

1. Gemini is instructed to generate only read-only SQL.
2. Python independently checks the generated SQL before displaying it.

The local validator blocks:

- `INSERT`
- `UPDATE`
- `DELETE`
- `DROP`
- `ALTER`
- `CREATE`
- Multiple SQL statements
- SQL comments
- Other potentially destructive commands

If a user requests a destructive operation, Gemini provides a safe `SELECT` query for reviewing the relevant records.

## Current Limitations

- The application generates SQLite queries only.
- It does not connect to or execute queries against a real database.
- Generated SQL should still be reviewed before production use.
- Free-tier Gemini API rate limits may temporarily return a `429` error.

## Future Improvements

- Validate SQL against an actual SQLite database
- Add a Streamlit web interface
- Support multiple SQL dialects
- Allow users to upload database schemas
- Add query-history management
- Deploy the application to Google Cloud

## Author

Ramkoteswara Rao Rampudi

Aspiring Data Engineer | Python | SQL | Generative AI