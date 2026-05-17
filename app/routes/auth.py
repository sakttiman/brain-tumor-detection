from fastapi import APIRouter, Request, HTTPException, status, Depends
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from datetime import datetime, timezone

from app.database import get_db
from app.models.user import LoginRequest, DoctorCreate
from app.services.auth_service import verify_password, hash_password, create_access_token

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
async def root():
    return RedirectResponse(url="/login", status_code=302)


@router.get("/login")
async def login_page(request: Request):
    token = request.cookies.get("access_token")
    if token:
        return RedirectResponse(url="/doctor/dashboard", status_code=302)
    return templates.TemplateResponse(request, "login.html", {})


@router.post("/auth/login")
async def do_login(body: LoginRequest):
    db = get_db()

    if body.role == "doctor":
        if not body.email:
            raise HTTPException(status_code=400, detail="Email required for doctor login")
        user = await db.users.find_one({"email": body.email.lower(), "role": "doctor"})
    else:
        if not body.mobile:
            raise HTTPException(status_code=400, detail="Mobile required for patient login")
        user = await db.users.find_one({"mobile": body.mobile, "role": "patient"})

    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(str(user["_id"]), user["role"])
    redirect = "/doctor/dashboard" if user["role"] == "doctor" else "/patient/dashboard"

    response = JSONResponse({"success": True, "redirect": redirect})
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=86400,
        samesite="lax",
    )
    return response


@router.get("/auth/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie("access_token")
    return response


# ── First-time setup ─────────────────────────────────────────────────────────

@router.get("/setup")
async def setup_page(request: Request):
    db = get_db()
    if await db.users.count_documents({"role": "doctor"}) > 0:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse(request, "setup.html", {})


@router.post("/setup")
async def do_setup(body: DoctorCreate):
    db = get_db()
    if await db.users.count_documents({"role": "doctor"}) > 0:
        raise HTTPException(status_code=403, detail="Setup already complete")

    if await db.users.find_one({"email": body.email.lower()}):
        raise HTTPException(status_code=400, detail="Email already registered")

    doc = {
        "role": "doctor",
        "name": body.name,
        "email": body.email.lower(),
        "password_hash": hash_password(body.password),
        "created_at": datetime.now(timezone.utc),
    }
    await db.users.insert_one(doc)
    return JSONResponse({"success": True, "redirect": "/login"})
