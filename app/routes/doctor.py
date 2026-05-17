from fastapi import APIRouter, Request, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from bson import ObjectId
from datetime import datetime, timezone

from app.deps import require_doctor
from app.database import get_db
from app.models.user import PatientCreate, DoctorCreate
from app.services.auth_service import hash_password
from app.services.tumor_service import analyze_image

router = APIRouter(prefix="/doctor", tags=["doctor"])
templates = Jinja2Templates(directory="app/templates")

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/bmp", "image/tiff", "image/webp"}


@router.get("/dashboard")
async def dashboard(request: Request, doctor=Depends(require_doctor)):
    db = get_db()
    doctor_oid = ObjectId(doctor["_id"])

    total_patients = await db.users.count_documents({"role": "patient", "created_by": doctor_oid})
    total_tests = await db.test_results.count_documents({"doctor_id": doctor_oid})
    positive = await db.test_results.count_documents({"doctor_id": doctor_oid, "has_tumor": True})

    pipeline = [
        {"$match": {"created_by": doctor_oid, "role": "patient"}},
        {"$sort": {"created_at": -1}},
        {"$limit": 8},
    ]
    recent_patients = await db.users.aggregate(pipeline).to_list(8)
    for p in recent_patients:
        p["_id"] = str(p["_id"])
        last = await db.test_results.find_one(
            {"patient_id": ObjectId(p["_id"])},
            sort=[("created_at", -1)],
            projection={"prediction": 1, "has_tumor": 1, "confidence": 1},
        )
        p["last_test"] = last

    return templates.TemplateResponse(
        request,
        "doctor/dashboard.html",
        {
            "doctor": doctor,
            "total_patients": total_patients,
            "total_tests": total_tests,
            "positive": positive,
            "recent_patients": recent_patients,
        },
    )


@router.get("/patients")
async def patients_list(request: Request, doctor=Depends(require_doctor)):
    db = get_db()
    doctor_oid = ObjectId(doctor["_id"])

    patients = await db.users.find(
        {"role": "patient", "created_by": doctor_oid}, sort=[("created_at", -1)]
    ).to_list(200)

    for p in patients:
        p["_id"] = str(p["_id"])
        count = await db.test_results.count_documents({"patient_id": ObjectId(p["_id"])})
        p["test_count"] = count

    return templates.TemplateResponse(
        request,
        "doctor/patients.html",
        {"doctor": doctor, "patients": patients},
    )


@router.post("/patients/create", status_code=201)
async def create_patient(body: PatientCreate, doctor=Depends(require_doctor)):
    db = get_db()

    if await db.users.find_one({"mobile": body.mobile, "role": "patient"}):
        raise HTTPException(status_code=400, detail="Mobile number already registered")

    doc = {
        "role": "patient",
        "name": body.name,
        "mobile": body.mobile,
        "password_hash": hash_password(body.password),
        "age": body.age,
        "gender": body.gender,
        "created_by": ObjectId(doctor["_id"]),
        "created_at": datetime.now(timezone.utc),
    }
    result = await db.users.insert_one(doc)
    return JSONResponse({"success": True, "patient_id": str(result.inserted_id)}, status_code=201)


@router.post("/create-doctor", status_code=201)
async def create_doctor(body: DoctorCreate, doctor=Depends(require_doctor)):
    """Any logged-in doctor can create additional doctor accounts."""
    db = get_db()
    if await db.users.find_one({"email": body.email.lower(), "role": "doctor"}):
        raise HTTPException(status_code=400, detail="Email already registered")
    doc = {
        "role": "doctor",
        "name": body.name,
        "email": body.email.lower(),
        "password_hash": hash_password(body.password),
        "created_at": datetime.now(timezone.utc),
    }
    result = await db.users.insert_one(doc)
    return JSONResponse({"success": True, "doctor_id": str(result.inserted_id)}, status_code=201)


@router.get("/patient/{patient_id}")
async def patient_detail(request: Request, patient_id: str, doctor=Depends(require_doctor)):
    db = get_db()
    doctor_oid = ObjectId(doctor["_id"])
    patient = await db.users.find_one(
        {"_id": ObjectId(patient_id), "role": "patient", "created_by": doctor_oid}
    )
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    patient["_id"] = str(patient["_id"])

    tests = await db.test_results.find(
        {"patient_id": ObjectId(patient_id)},
        sort=[("created_at", -1)],
        projection={"original_image": 0, "annotated_image": 0},
    ).to_list(100)
    for t in tests:
        t["_id"] = str(t["_id"])

    return templates.TemplateResponse(
        request,
        "doctor/patient_detail.html",
        {"doctor": doctor, "patient": patient, "tests": tests},
    )


@router.get("/test/{patient_id}")
async def test_page(request: Request, patient_id: str, doctor=Depends(require_doctor)):
    db = get_db()
    patient = await db.users.find_one(
        {"_id": ObjectId(patient_id), "role": "patient", "created_by": ObjectId(doctor["_id"])}
    )
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    patient["_id"] = str(patient["_id"])
    return templates.TemplateResponse(
        request,
        "doctor/test.html",
        {"doctor": doctor, "patient": patient},
    )


@router.post("/test/{patient_id}/run")
async def run_test(
    patient_id: str,
    file: UploadFile = File(...),
    doctor=Depends(require_doctor),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported image format")

    image_bytes = await file.read()
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 10 MB)")

    db = get_db()
    patient = await db.users.find_one(
        {"_id": ObjectId(patient_id), "role": "patient", "created_by": ObjectId(doctor["_id"])}
    )
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    analysis = await analyze_image(image_bytes, file.filename or "upload.jpg")

    doc = {
        **analysis,
        "patient_id": ObjectId(patient_id),
        "doctor_id": ObjectId(doctor["_id"]),
        "created_at": datetime.now(timezone.utc),
    }
    result = await db.test_results.insert_one(doc)

    return JSONResponse(
        {
            "success": True,
            "test_id": str(result.inserted_id),
            "prediction": analysis["prediction"],
            "has_tumor": analysis["has_tumor"],
            "probability": analysis["probability"],
            "confidence": analysis["confidence"],
            "annotated_image": analysis["annotated_image"],
        }
    )
