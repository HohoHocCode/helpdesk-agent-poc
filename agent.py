"""Helpdesk chạy offline, theo cách mô phỏng model trong lab buổi 1."""

import argparse
import json
import re
from collections import Counter

from intent import Request, classify
from tools import lookup_order, lookup_stock

TOOLS = {"lookup_order": lookup_order, "lookup_stock": lookup_stock}
FAQ = {
    "shipping_fee": "Tiệm tính phí giao hàng 20.000 đồng cho mỗi đơn.",
    "return_policy": "Bạn có thể đổi hàng chưa sử dụng trong 7 ngày nếu còn hóa đơn.",
    "handoff": "Bạn hãy liên hệ nhân viên tại quầy. Bản demo chưa kết nối tổng đài.",
}


def decide(question: str, request: Request, result: dict | None) -> str | tuple:
    """Trả lời ngay hoặc đề xuất một lời gọi công cụ cho vòng lặp."""
    if result is not None:
        if "error" in result:
            return result["error"]
        if "order_id" in result:
            return f"Đơn {result['order_id']} {result['status']}."
        if result["quantity"] == 0:
            return f"{result['name']} hiện đã hết hàng."
        return f"{result['name']} còn {result['quantity']} sản phẩm."

    if request.intent == "order_status":
        if not request.order_id:
            return "Bạn cho mình mã đơn, ví dụ DH1001, để tra cứu nhé."
        return "lookup_order", {"order_id": request.order_id, "phone": request.phone}
    if request.intent == "stock":
        sku = re.search(r"\bSP[0-9]{2}\b", question.upper())
        if not sku:
            return "Bạn cho mình mã sản phẩm, ví dụ SP01, để kiểm tra tồn kho nhé."
        return "lookup_stock", {"sku": sku[0]}
    return FAQ.get(request.intent, "Bạn cần tra đơn, xem tồn kho hay hỏi chính sách?")


def run(question: str, budget: int = 4, max_repeats: int = 2) -> str:
    request = classify(question)
    lines = [f"Khách: {question}", f"Phân loại: {request.model_dump_json()}"]
    seen = Counter()
    result = None

    for step in range(1, budget + 1):
        action = decide(question, request, result)
        if isinstance(action, str):
            lines.append(f"Bước {step} | Trả lời: {action}")
            break

        name, args = action
        key = (name, json.dumps(args, sort_keys=True, ensure_ascii=False))
        seen[key] += 1
        if seen[key] > max_repeats:
            lines.append(f"Bước {step} | Dừng: {name} lặp lại. Vui lòng gặp nhân viên.")
            break

        lines.append(f"Bước {step} | Gọi {name} {key[1]}")
        try:
            result = TOOLS[name](**args)
        except TimeoutError:
            lines.append("Công cụ không phản hồi, thử lại trong giới hạn cho phép.")
            result = None
            continue
        except (OSError, ValueError, KeyError):
            lines.append("Dừng: dữ liệu không đọc được. Vui lòng gặp nhân viên.")
            break
        lines.append("Kết quả: " + json.dumps(result, ensure_ascii=False))
    else:
        lines.append(f"Dừng: đã hết ngân sách {budget} bước, chưa có câu trả lời.")

    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Hỏi Tiệm Mực Mây")
    parser.add_argument("question", help="Câu hỏi của khách")
    parser.add_argument("--budget", type=int, default=4, help="Số bước tối đa")
    args = parser.parse_args()
    if args.budget < 1:
        parser.error("--budget phải lớn hơn 0")
    print(run(args.question, budget=args.budget))
