from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timedelta
import random

from typing import Optional

# ----------------------
# Модель запроса
# ----------------------
class RegisterForm(BaseModel):
    username: str
    email: EmailStr
    password: str
    password2: str
    card_number: Optional[str] = None
    cvv: Optional[str] = None
    expiry_date: Optional[str] = None
    cardholder: Optional[str] = None

class VerifyForm(BaseModel):
    email: EmailStr
    code: str

class ResendForm(BaseModel):
    email: EmailStr

# ----------------------
# Инициализация FastAPI и Mongo
# ----------------------
app = FastAPI()
client = AsyncIOMotorClient("mongodb://mongo:27017")
db = client.cinemood_db

CODE_TTL = 10  # минут
MAX_ATTEMPTS = 5

# ----------------------
# /register
# ----------------------
@app.post("/register")
async def register(data: RegisterForm):
    if data.password != data.password2:
        raise HTTPException(status_code=400, detail="Пароли не совпадают")

    existing_user = await db.users.find_one({"email": data.email})
    code = str(random.randint(100000, 999999))

    if existing_user:
        if existing_user.get("verified"):
            return {"info_message": "Этот email уже подтвержден."}
        else:
            await db.users.update_one(
                {"email": data.email},
                {"$set": {
                    "username": data.username,
                    "password": data.password,
                    "card_number": data.card_number,
                    "cvv": data.cvv,
                    "expiry_date": data.expiry_date,
                    "cardholder": data.cardholder,
                    "code": code,
                    "code_created_at": datetime.utcnow(),
                    "attempts": 0
                }}
            )
    else:
        await db.users.insert_one({
            "username": data.username,
            "email": data.email,
            "password": data.password,
            "card_number": data.card_number,
            "cvv": data.cvv,
            "expiry_date": data.expiry_date,
            "cardholder": data.cardholder,
            "code": code,
            "code_created_at": datetime.utcnow(),
            "verified": False,
            "attempts": 0
        })

    # Здесь можно вызвать send_verification_email(data.email, code)
    return {"message": "Код подтверждения отправлен на email", "email": data.email}


# ----------------------
# /verify
# ----------------------
@app.post("/verify")
async def verify(data: VerifyForm):
    user = await db.users.find_one({"email": data.email})
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    created_at = user.get("code_created_at")
    if created_at and datetime.utcnow() - created_at > timedelta(minutes=CODE_TTL):
        raise HTTPException(status_code=400, detail="Код подтверждения истёк")

    if str(user.get("code")) != str(data.code):
        raise HTTPException(status_code=400, detail="Неверный код")

    if user.get("verified"):
        return {"info_message": "Email уже подтверждён"}

    await db.users.update_one({"email": data.email}, {"$set": {"verified": True}})
    return {"success_message": "Email подтвержден!"}


# ----------------------
# /resend_code
# ----------------------
@app.post("/resend_code")
async def resend_code(data: ResendForm):
    user = await db.users.find_one({"email": data.email})
    if not user:
        raise HTTPException(status_code=404, detail="Email не найден")

    if user.get("verified"):
        raise HTTPException(status_code=400, detail="Email уже подтвержден")

    created_at = user.get("code_created_at")
    if created_at and datetime.utcnow() - created_at < timedelta(seconds=60):
        raise HTTPException(status_code=429, detail="Новый код можно запросить через 1 минуту")

    code = str(random.randint(100000, 999999))
    await db.users.update_one(
        {"email": data.email},
        {"$set": {"code": code, "code_created_at": datetime.utcnow(), "attempts": 0}}
    )

    # send_verification_email(data.email, code)
    return {"message": "Новый код отправлен на email", "email": data.email}
