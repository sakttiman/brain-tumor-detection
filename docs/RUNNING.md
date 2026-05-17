# Running the Project

## Prerequisites

- Docker + Docker Compose (for containerized run)
- Python 3.10+ (for local dev)
- MongoDB Atlas account (already configured)

---

## Option 1 — Docker (Recommended)

```bash
# Clone / enter the project
cd Brain_Tumor_Detection-ML-main

# Copy environment file and edit if needed
cp .env.example .env

# Build and start
docker compose up --build

# App is now live at http://localhost:8000
```

To run in background:
```bash
docker compose up --build -d
docker compose logs -f   # stream logs
docker compose down      # stop
```

---

## Option 2 — Local Development

### 1. Create a virtual environment

```bash
python -m python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env — the MongoDB URL is pre-filled with the project credentials
```

### 4. Start the server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The app is now at **http://localhost:8000**

---

## First-Time Setup

1. Open **http://localhost:8000** in your browser
2. You will be redirected to `/setup` (only shown when no doctors exist)
3. Create your first **Doctor** account
4. Log in as that doctor
5. Create patient accounts from the Patients page
6. Patients log in using their **mobile number + password** at `/login`

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGODB_URL` | *(Atlas URL)* | MongoDB connection string |
| `DB_NAME` | `brain_tumor_db` | Database name |
| `SECRET_KEY` | *(random)* | JWT signing key — **change in production** |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token lifetime (24 h) |
| `MODEL_PATH` | `brain_tumor_detector.h5` | Path to Keras model file |

---

## Useful Commands

```bash
# Check running containers
docker compose ps

# Rebuild after code changes
docker compose up --build

# Enter the running container
docker compose exec app bash

# View logs
docker compose logs app -f
```
