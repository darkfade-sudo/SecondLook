# SecondLook - Invoice-Fraud Firewall

SecondLook protects small businesses against CEO fraud, invoice spoofing, and bank detail modification scams.

## Setup & Running

### Backend (Django)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python manage.py makemigrations vault
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

### Frontend (React & Vite) 
```bash
cd frontend
npm install
npm run dev
```

## Demo Logins
For local demonstrations only, use these seeded accounts (password `demo12345` for both):
- Owner account: `owner`
- Clerk account: `clerk`

*Note: This is a development setup.*
