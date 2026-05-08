if exist venv\Scripts\activate (
    echo ✅ Activating virtual environment...
    call venv\Scripts\activate
) else (
    echo ⚠️ Virtual environment not found. Creating one...
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
)