Sales Email Dashboard
=====================

Setup:
------
1. Extract the ZIP folder

2. Open terminal/command prompt and navigate to the folder:
   cd path/to/sales_dashboard

3. Create and activate virtual environment:
   python -m venv venv
   venv\Scripts\activate  (Windows)
   source venv/bin/activate  (Mac/Linux)

4. Install dependencies:
   pip install -r requirements.txt


5. Run:
   streamlit run app.py

6. (optional)
If it gives Error, may change to cmd


Features:
---------
- KPIs showing total emails and unique companies
- Three charts: emails over time, by salesperson, and by company
- Filters for date range, salesperson, and company
- Form to add new email entries


The dashboard opens at http://localhost:8501
