import os

# Where the FastAPI server is running. Override with: API_URL=... streamlit run app.py
API_URL = os.getenv("API_URL", "http://localhost:8000")
