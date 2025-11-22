import re
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from fastapi import Form


class RegisterForm(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)
    password2: str = Field(..., min_length=6, max_length=100)
    card_number: Optional[str] = Field(None, min_length=13, max_length=19)
    cvv: Optional[str] = Field(None, min_length=3, max_length=4)
    expiry_date: Optional[str] = Field(None, regex=r"^(0[1-9]|1[0-2])\/?([0-9]{2})$")  # MM/YY
    cardholder: Optional[str] = Field(None, min_length=3, max_length=100)

    @field_validator("*", mode="before")
    def strip_strings(cls, v):
        if isinstance(v, str):
            return v.strip()
        return v

    @field_validator("username")
    def username_no_spaces(cls, v):
        if " " in v:
            raise ValueError("Username не должен содержать пробелы")
        return v

    @field_validator("password")
    def password_strength(cls, v):
        if not re.search(r"[A-Za-z]", v):
            raise ValueError("Пароль должен содержать буквы")
        if not re.search(r"\d", v):
            raise ValueError("Пароль должен содержать цифры")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Пароль должен содержать спецсимвол")
        return v

    @field_validator("password2")
    def passwords_match(cls, v, values):
        if "password" in values and v != values["password"]:
            raise ValueError("Пароли не совпадают")
        return v

    @classmethod
    def as_form(
        cls,
        username: str = Form(...),
        email: EmailStr = Form(...),
        password: str = Form(...),
        password2: str = Form(...),
        card_number: Optional[str] = Form(None),
        cvv: Optional[str] = Form(None),
        expiry_date: Optional[str] = Form(None),
        cardholder: Optional[str] = Form(None),
    ):
        return cls(
            username=username,
            email=email,
            password=password,
            password2=password2,
            card_number=card_number,
            cvv=cvv,
            expiry_date=expiry_date,
            cardholder=cardholder
        )
