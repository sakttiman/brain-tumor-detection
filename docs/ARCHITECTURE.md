# Architecture

## Overview

```
Browser ──► FastAPI (Jinja2 + REST) ──► MongoDB Atlas
                    │
                    ▼
             TensorFlow Model
             (brain_tumor_detector.h5)
```

## Stack

| Layer       | Technology                     | Rationale                                  |
|-------------|--------------------------------|--------------------------------------------|
| Backend     | FastAPI + Uvicorn              | Async, fast, auto-docs, great DX           |
| Templates   | Jinja2 + Tailwind CSS          | Server-side rendering, no build step       |
| Database    | MongoDB Atlas (motor async)    | Flexible schema for medical records        |
| Auth        | JWT (httpOnly cookies)         | Stateless, secure, browser-native          |
| ML          | TensorFlow/Keras + OpenCV      | Existing trained model reused as-is        |
| Container   | Docker + Docker Compose        | Reproducible environments                  |

## Authentication Flow

```
POST /auth/login  ──►  Validate credentials in MongoDB
                   ──►  Create JWT (role + user_id in payload)
                   ──►  Set httpOnly cookie "access_token"
                   ──►  Redirect to /doctor/dashboard or /patient/dashboard
```

JWT payload:
```json
{ "sub": "<user_id>", "role": "doctor|patient", "exp": <timestamp> }
```

## Role-Based Access

- `require_doctor` dependency: verifies JWT + role == "doctor"
- `require_patient` dependency: verifies JWT + role == "patient"
- Unauthenticated requests redirect to `/login`
- Cross-role access returns HTTP 403

## ML Pipeline

1. Image uploaded as multipart form
2. `preprocess_image()` — grayscale → CLAHE → GaussianBlur → hist equalization → sharpen → resize 150×150
3. Ensemble: 4 variants (standard, multi-scale, flipped, rotated) with weights [0.4, 0.3, 0.15, 0.15]
4. Calibration: push predictions away from 0.5 boundary
5. `DisplayTumor.findTumorLocation()` — threshold → morphology → contour → annotate
6. Both original and annotated images stored as base64 in MongoDB

## Database Schema

### users collection
```json
{
  "_id": ObjectId,
  "role": "doctor | patient",
  "name": "string",
  "email": "string (doctors only)",
  "mobile": "string (patients only)",
  "password_hash": "bcrypt hash",
  "age": "number (optional, patients)",
  "gender": "string (optional, patients)",
  "created_by": "ObjectId (patients: which doctor created them)",
  "created_at": "ISODate"
}
```

### test_results collection
```json
{
  "_id": ObjectId,
  "patient_id": ObjectId,
  "doctor_id": ObjectId,
  "prediction": "TUMOR DETECTED | NO TUMOR DETECTED",
  "has_tumor": "boolean",
  "probability": "float 0.0–1.0",
  "confidence": "float 0.0–100.0",
  "image_filename": "string",
  "original_image": "base64 string",
  "annotated_image": "base64 string",
  "created_at": "ISODate"
}
```

## Security Decisions

- Passwords hashed with bcrypt (passlib, cost factor 12)
- JWT stored in httpOnly cookie (not localStorage — XSS safe)
- Patients cannot access other patients' data (server-side filtering by patient_id)
- Doctors cannot access another doctor's patients (filtered by created_by)
- Setup page (`/setup`) only accessible when no doctors exist in DB
