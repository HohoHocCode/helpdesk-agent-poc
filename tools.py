"""Hai công cụ chỉ đọc. Dữ liệu nằm cạnh mã nguồn, độc lập thư mục chạy."""

import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def lookup_order(order_id: str, phone: str | None = None) -> dict:
    orders = json.loads((DATA / "orders.json").read_text(encoding="utf-8"))
    order = orders.get(order_id)
    if not order or (phone is not None and order["phone"] != phone):
        return {"error": "Không tìm thấy đơn khớp với thông tin đã cung cấp."}
    return {"order_id": order_id, "status": order["status"]}


def lookup_stock(sku: str) -> dict:
    products = json.loads((DATA / "stock.json").read_text(encoding="utf-8"))
    item = products.get(sku)
    if not item:
        return {"error": "Không tìm thấy sản phẩm. Bạn kiểm tra lại mã SP nhé."}
    return {"sku": sku, "name": item["name"], "quantity": item["quantity"]}
