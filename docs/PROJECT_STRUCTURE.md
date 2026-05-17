# Project Structure

```
Brain_Tumor_Detection-ML-main/
├── app/                          # FastAPI application
│   ├── __init__.py
│   ├── main.py                   # App entry point, startup events
│   ├── config.py                 # Settings (env vars via pydantic-settings)
│   ├── database.py               # MongoDB async connection (motor)
│   ├── deps.py                   # FastAPI dependencies (auth, DB)
│   ├── models/
│   │   ├── user.py               # Doctor / Patient Pydantic models
│   │   └── test_result.py        # TestResult model
│   ├── ml/
│   │   ├── predict.py            # Ensemble tumor prediction (adapted)
│   │   └── display.py            # Tumor localization & annotation (adapted)
│   ├── services/
│   │   ├── auth_service.py       # JWT creation/verification, password hash
│   │   └── tumor_service.py      # Orchestrates ML predict + display
│   ├── routes/
│   │   ├── auth.py               # /login, /auth/login, /auth/logout, /setup
│   │   ├── doctor.py             # /doctor/* routes
│   │   └── patient.py            # /patient/* routes
│   ├── templates/
│   │   ├── base.html             # Sidebar layout (authenticated pages)
│   │   ├── login.html            # Split-screen login
│   │   ├── setup.html            # First-time doctor registration
│   │   ├── doctor/
│   │   │   ├── dashboard.html
│   │   │   ├── patients.html
│   │   │   ├── patient_detail.html
│   │   │   └── test.html
│   │   └── patient/
│   │       ├── dashboard.html
│   │       └── result.html
│   └── static/
│       ├── css/custom.css
│       └── js/app.js
├── docs/                         # Documentation
│   ├── README.md
│   ├── ARCHITECTURE.md
│   ├── API_REFERENCE.md
│   ├── RUNNING.md
│   └── PROJECT_STRUCTURE.md
├── brain_tumor_detector.h5       # Pre-trained Keras model (168 KB)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env                          # Local secrets (gitignored)
├── .env.example                  # Template for .env
│
│   # Legacy desktop GUI (kept for reference)
├── predictTumor.py
├── displayTumor.py
├── frames.py
└── gui.py
```
