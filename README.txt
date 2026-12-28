BLOODCONNECT - STUDENT PROJECT
BloodConnect – Smart Blood Donor and Emergency Blood Matching System

Live Website

https://bloodconnect-rzsh.onrender.com

Note: Anyone can access the live website using the link above.

Run Locally

To run this project on your own computer, follow the installation instructions below.

1. Install Python 3 and MySQL Server + MySQL Workbench.
2. Open this folder in VS Code.
3. In MySQL Workbench, open schema.sql and click the lightning bolt to run it.
4. In VS Code, open Terminal > New Terminal and run:

   py -m venv .venv
   .venv\Scripts\activate
   py -m pip install -r requirements.txt

5. In PowerShell, set your local MySQL password (do not share it):

   $env:DB_PASSWORD="YOUR_MYSQL_PASSWORD"
   $env:FLASK_SECRET_KEY="replace-with-a-long-random-secret"
   py app.py

6. Open http://127.0.0.1:5000 in your browser.

This is a learning prototype. Use test data only. Blood group alone does not
confirm transfusion compatibility or donor eligibility. A blood bank or qualified
health professional must verify both. Do not publish real donor contact details.
