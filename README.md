Open VS Code terminal.
Step 1: Create virtual environment
python -m venv .venv
Step 2: Activate
.venv\Scripts\activate
Step 3: Install packages
pip install -r requirements.txt
Step 4: Run application
uvicorn app.main:app --reload
Step 5: Open browser
http://127.0.0.1:8000
Step 6: Open API testing
http://127.0.0.1:8000/docs
Select POST /api/analyse → Try it out.
Use this fictional suspicious transaction:
{
  "login_hour": 2,
  "failed_logins_24h": 6,
  "new_device": 1,
  "new_location": 1,
  "transaction_amount": 12500,
  "transactions_last_hour": 6,
  "account_age_days": 3
}
Click Execute.
You will receive:
Fraud prediction
Risk probability
Risk level
Suspicious activity indicators
Security recommendation
The model uses synthetic training data, so its predictions are for demonstration, not real financial decisions.
