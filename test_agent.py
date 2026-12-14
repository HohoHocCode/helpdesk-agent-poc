import unittest
from unittest.mock import Mock, patch

from pydantic import ValidationError

from agent import TOOLS, run
from intent import Request, classify
from tools import lookup_order, lookup_stock


class TestHelpdesk(unittest.TestCase):
    def test_schema(self):
        req = classify("Đơn dh-1001 của số 000 000 0001 tới đâu rồi?")
        self.assertEqual(req.model_dump(), {
            "intent": "order_status", "order_id": "DH1001", "phone": "0000000001"
        })
        with self.assertRaises(ValidationError):
            Request(intent="order_status", order_id="abc")

    def test_order(self):
        self.assertIn("Đơn DH1001 đang giao", run("Tra đơn DH1001"))
        self.assertIn("error", lookup_order("DH1001", "0000000002"))
        self.assertIn("error", lookup_order("DH9999"))

    def test_stock(self):
        self.assertEqual(lookup_stock("SP01")["quantity"], 12)
        self.assertIn("đã hết hàng", run("Còn SP02 không?"))
        self.assertIn("Không tìm thấy", run("Còn SP99 không?"))

    def test_missing_id(self):
        self.assertNotIn("Gọi lookup", run("Đơn của mình đến đâu rồi?"))
        self.assertIn("mã sản phẩm", run("Còn hàng không?"))

    def test_faq(self):
        self.assertIn("20.000", run("Phí giao hàng?"))
        self.assertIn("7 ngày", run("Mình muốn đổi hàng"))
        self.assertIn("tại quầy", run("Cho gặp nhân viên"))

    def test_budget(self):
        trace = run("Tra đơn DH1001", budget=1)
        self.assertIn("hết ngân sách", trace)
        self.assertNotIn("Trả lời:", trace)

    def test_loop_detector(self):
        slow_tool = Mock(side_effect=TimeoutError)
        with patch.dict(TOOLS, {"lookup_order": slow_tool}):
            trace = run("Đơn DH1001?", budget=8, max_repeats=2)
        self.assertIn("Bước 3 | Dừng: lookup_order lặp lại", trace)
        self.assertEqual(slow_tool.call_count, 2)


if __name__ == "__main__":
    unittest.main()
