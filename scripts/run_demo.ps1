# Optional: copy .env.example to .env and set OPENAI_API_KEY for real LLM output.
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" -m src.main
