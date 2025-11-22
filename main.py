from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timedelta
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import random
import bcrypt
from utils.email_service import send_verification_email
import logging

app = FastAPI()

CODE_TTL = 10
MAX_ATTEMPTS = 5

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

client = AsyncIOMotorClient("mongodb://mongo:27017")
db = client.cinemood_db

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    form_data = await request.form() if request.method == "POST" else {}
    email = form_data.get("email") or request.query_params.get("email", "")

    return templates.TemplateResponse(
        "verify.html",
        {
            "request": request,
            "email": email,
            "error_message": "Слишком много попыток. Подождите немного и попробуйте снова."
        },
        status_code=429
    )


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("reg2.html", {"request": request})


@app.post("/register")
async def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(""),
    cardholder: str = Form(...)
):
    try:
        existing_user = await db.users.find_one({"email": email})
        code = str(random.randint(100000, 999999))

        if existing_user:
            if existing_user.get("verified"):
                return templates.TemplateResponse(
                    "reg2.html",
                    {"request": request, "info_message": "Этот email уже подтвержден."}
                )
            else:
                await db.users.update_one(
                    {"email": email},
                    {"$set": {
                        "username": username,
                        "password": password,
                        "cardholder": cardholder,
                        "code": code,
                        "code_created_at": datetime.utcnow(),
                        "attempts": 0
                    }}
                )
        else:
            await db.users.insert_one({
                "username": username,
                "email": email,
                "password": password,
                "cardholder": cardholder,
                "code": code,
                "code_created_at": datetime.utcnow(),
                "verified": False,
                "attempts": 0
            })

        await send_verification_email(email, code)
        return templates.TemplateResponse("verify.html", {"request": request, "email": email})

    except Exception as e:
        return templates.TemplateResponse(
            "reg2.html",
            {"request": request, "error_message": f"Ошибка регистрации: {e}"}
        )


@app.post("/verify")
@limiter.limit("5/minute")
async def verify(request: Request, email: str = Form(...), code: str = Form(...)):
    user = await db.users.find_one({"email": email})
    if not user:
        return templates.TemplateResponse(
            "verify.html",
            {"request": request, "email": email, "error_message": "Пользователь с таким email не найден"}
        )

    created_at = user.get("code_created_at")
    if created_at and datetime.utcnow() - created_at > timedelta(minutes=CODE_TTL):
        return templates.TemplateResponse(
            "verify.html",
            {"request": request, "email": email, "error_message": "Код подтверждения истёк! Запросите новый."}
        )

    db_code = str(user.get("code")).strip()
    if db_code == str(code).strip():
        if user.get("verified"):
            return templates.TemplateResponse(
                "verify.html",
                {"request": request, "email": email, "info_message": "Этот email уже был подтвержден."}
            )

        await db.users.update_one({"email": email}, {"$set": {"verified": True}})
        return templates.TemplateResponse(
            "verify.html",
            {"request": request, "email": email, "success_message": "Email подтвержден!"}
        )
    else:
        return templates.TemplateResponse(
            "verify.html",
            {"request": request, "email": email, "error_message": "Неверный код! Попробуйте снова."}
        )


@app.post("/resend_code")
@limiter.limit("3/minute")
async def resend_code(request: Request, email: str = Form(...)):
    user = await db.users.find_one({"email": email})
    if not user:
        return HTMLResponse("<h2>Email не найден. Зарегистрируйтесь снова.</h2>", status_code=404)

    if user.get("verified"):
        return HTMLResponse("<h2>Этот email уже подтвержден!</h2>", status_code=400)

    created_at = user.get("code_created_at")
    if created_at and datetime.utcnow() - created_at < timedelta(seconds=60):
        return HTMLResponse("<h2>Новый код можно запросить через 1 минуту.</h2>", status_code=429)

    code = str(random.randint(100000, 999999))
    await db.users.update_one(
        {"email": email},
        {"$set": {"code": code, "code_created_at": datetime.utcnow(), "attempts": 0}}
    )

    await send_verification_email(email, code)
    return templates.TemplateResponse("verify.html", {"request": request, "email": email})
