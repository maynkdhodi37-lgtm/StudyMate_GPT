# StudyMate_GPT — Secure Week 1 Foundation

## What is included
- Streamlit frontend
- FastAPI authentication backend
- SQLite database
- OTP email verification
- Password hashing with bcrypt
- OTP hashing + expiry + attempt limit
- Parameterized SQL queries
- Environment-based secrets
- Login/Register flow
- Dashboard + sidebar
- Logout/session handling
- Basic API rate limiting
- CORS restricted to local Streamlit origin

## Run on Windows

### 1. Create environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install packages
```bash
pip install -r requirements.txt
```

### 3. Configure secrets
Copy `.env.example` to `.env`.

Set:
```text
EMAIL_USER=yourgmail@gmail.com
EMAIL_APP_PASSWORD=your_gmail_app_password
```

Never commit `.env`.

### 4. Start API
Terminal 1:
```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Second way to start 
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload 
```
### 5. Start Streamlit
Terminal 2:
```bash
streamlit run app.py
```

Open the Streamlit URL shown in the terminal.

## Security notes
- Never store plaintext passwords.
- Never put email/API credentials in source code.
- OTPs are stored hashed and expire.
- OTP verification has an attempt limit.
- Database queries use parameters.
- API errors do not expose SMTP credentials or internal exceptions.
- The current rate limiter is for development. For production, use a shared rate limiter such as Redis/API gateway.
