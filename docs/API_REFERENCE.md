# API Reference

All page routes return HTML (Jinja2). Action endpoints return JSON.

## Auth

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | `/` | Redirect to login | — |
| GET | `/login` | Login page | — |
| POST | `/auth/login` | Authenticate (JSON body) | — |
| GET | `/auth/logout` | Clear cookie + redirect | Any |
| GET | `/setup` | First-time setup page | — (only if no doctors exist) |
| POST | `/setup` | Create first doctor account | — |

### POST /auth/login

Request:
```json
{ "email": "dr@hospital.com", "password": "secret", "role": "doctor" }
```
or
```json
{ "mobile": "9876543210", "password": "secret", "role": "patient" }
```

Response (200):
```json
{ "success": true, "redirect": "/doctor/dashboard" }
```

Response (401):
```json
{ "detail": "Invalid credentials" }
```

---

## Doctor Routes (require Doctor JWT cookie)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/doctor/dashboard` | Dashboard with stats + recent patients |
| GET | `/doctor/patients` | Full patient list |
| POST | `/doctor/patients/create` | Create new patient |
| GET | `/doctor/patient/{patient_id}` | Patient detail + test history |
| GET | `/doctor/test/{patient_id}` | MRI upload page |
| POST | `/doctor/test/{patient_id}/run` | Run analysis (multipart/form-data) |

### POST /doctor/patients/create

Request (JSON):
```json
{
  "name": "John Doe",
  "mobile": "9876543210",
  "password": "temp_password",
  "age": 45,
  "gender": "Male"
}
```

Response (201):
```json
{ "success": true, "patient_id": "<ObjectId>" }
```

### POST /doctor/test/{patient_id}/run

Request: `multipart/form-data` with field `file` (image)

Response (200):
```json
{
  "success": true,
  "test_id": "<ObjectId>",
  "prediction": "TUMOR DETECTED",
  "has_tumor": true,
  "probability": 0.8432,
  "confidence": 68.6,
  "annotated_image": "<base64 JPEG>"
}
```

---

## Patient Routes (require Patient JWT cookie)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/patient/dashboard` | Patient's own test history |
| GET | `/patient/result/{test_id}` | Detailed result view |
