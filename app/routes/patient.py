from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from bson import ObjectId

from app.deps import require_patient
from app.database import get_db

router = APIRouter(prefix="/patient", tags=["patient"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/dashboard")
async def dashboard(request: Request, patient=Depends(require_patient)):
    db = get_db()
    patient_oid = ObjectId(patient["_id"])

    tests = await db.test_results.find(
        {"patient_id": patient_oid},
        sort=[("created_at", -1)],
        projection={"original_image": 0, "annotated_image": 0},
    ).to_list(100)

    for t in tests:
        t["_id"] = str(t["_id"])

    total = len(tests)
    positive = sum(1 for t in tests if t.get("has_tumor"))

    return templates.TemplateResponse(
        request,
        "patient/dashboard.html",
        {
            "patient": patient,
            "tests": tests,
            "total": total,
            "positive": positive,
        },
    )


@router.get("/result/{test_id}")
async def result_detail(request: Request, test_id: str, patient=Depends(require_patient)):
    db = get_db()
    test = await db.test_results.find_one(
        {"_id": ObjectId(test_id), "patient_id": ObjectId(patient["_id"])}
    )
    if not test:
        raise HTTPException(status_code=404, detail="Result not found")

    test["_id"] = str(test["_id"])

    return templates.TemplateResponse(
        request,
        "patient/result.html",
        {"patient": patient, "test": test},
    )
