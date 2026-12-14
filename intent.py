"""Phân loại câu hỏi ngắn bằng từ khóa, theo chế độ offline của bài lab."""

import re
import unicodedata
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")

    intent: Literal[
        "order_status", "stock", "shipping_fee", "return_policy", "handoff", "unknown"
    ]
    order_id: str | None = Field(default=None, pattern=r"^DH[0-9]{4}$")
    phone: str | None = Field(default=None, pattern=r"^0[0-9]{9}$")


def normalize(text: str) -> str:
    raw = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(c for c in raw if not unicodedata.combining(c))


def classify(question: str) -> Request:
    text = normalize(question)
    order = re.search(r"\bdh[ -]?([0-9]{4})\b", text)
    phone = re.search(r"(?<!\w)0(?:[ .-]?[0-9]){9}(?![0-9])", text)

    if re.search(r"\b(nhan vien|tu van vien|gap nguoi)\b", text):
        intent = "handoff"
    elif re.search(r"\b(doi|tra hang|hoan tien)\b", text):
        intent = "return_policy"
    elif re.search(r"\b(phi (giao|ship|van chuyen)|tien ship|cuoc ship)\b", text):
        intent = "shipping_fee"
    elif re.search(r"\b(sp[0-9]{2}|ton kho|con hang|het hang|con bao nhieu)\b", text):
        intent = "stock"
    elif order or re.search(r"\b(don|ma don|giao den dau)\b", text):
        intent = "order_status"
    else:
        intent = "unknown"

    return Request(
        intent=intent,
        order_id="DH" + order[1] if order else None,
        phone=re.sub(r"\D", "", phone[0]) if phone else None,
    )
