# Customer Satisfaction Analysis Dashboard

## Project overview
A beginner-friendly Python dashboard that analyzes customer ratings and written feedback. It shows key metrics, rating distribution, category performance, recommendation counts, common concern keywords, and simple business insights.

## Files
- `app.py` - Streamlit dashboard code
- `customer_feedback.csv` - sample customer survey dataset (synthetic demo data)
- `requirements.txt` - required Python packages

## Run on Windows (PowerShell)
1. Install Python 3.10 or newer from https://www.python.org/downloads/ and select "Add Python to PATH".
2. Extract this project ZIP.
3. Open the extracted `Customer_Satisfaction_Analysis` folder.
4. Click the folder address bar, type `powershell`, and press Enter.
5. Create a virtual environment:
   `python -m venv .venv`
6. Activate it:
   `.venv\Scripts\Activate.ps1`
   If PowerShell blocks activation, run:
   `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
   then activate again.
7. Install packages:
   `python -m pip install -r requirements.txt`
8. Start the dashboard:
   `python -m streamlit run app.py`
9. A browser tab should open. If not, copy the Local URL shown in the terminal (usually http://localhost:8501).

## Use your own survey data
Use the included CSV as a template. Required column names:
`Customer_ID, Date, Category, Rating, Feedback, Recommend`

- Rating must be a number from 1 to 5.
- Date should be a date such as `2026-12-01`.
- Recommend can contain Yes/No.
- Feedback should contain the customer's written comment.

Use the sidebar uploader to load your own CSV.

## Important
The included CSV is synthetic sample data created for demonstrating the project. Do not describe it as actual customer research. Replace it with real survey responses if you have them. The concern detector uses keyword matching, not an AI sentiment model.
