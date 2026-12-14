# Helpdesk Agent – Tiệm Mực Mây

Mực Mây là một cửa hàng văn phòng phẩm hư cấu. Bài thực hành buổi 1 mô phỏng trợ lý trả lời khách mua bút và sổ tay. Đơn hàng, số điện thoại và số lượng tồn đều là dữ liệu giả.

## Năm loại yêu cầu

| Ý định | Ví dụ |
| --- | --- |
| `order_status` | Đơn DH1001 của mình đến đâu rồi? |
| `stock` | Sổ chấm bi SP02 còn hàng không? |
| `shipping_fee` | Phí giao hàng bao nhiêu? |
| `return_policy` | Mua nhầm màu thì đổi được không? |
| `handoff` | Mình muốn gặp nhân viên. |

## Chạy thử

Dùng Python 3.10 trở lên. Từ thư mục dự án, chạy các lệnh sau trong môi trường Python của bạn.

```bash
python -m pip install -r requirements.txt
python agent.py "Đơn DH1001 của số 000 000 0001 tới đâu rồi?"
python agent.py "Sổ chấm bi SP02 còn hàng không?"
python -m unittest -v
```

Có thể dùng các mã đơn `DH1001` đến `DH1003` và mã sản phẩm `SP01` đến `SP03`. Chỉ nhập dữ liệu giả vì bản demo in cả câu hỏi và tham số công cụ.

Chạy `python demo.py` để chạy ba câu mẫu và ghi lại [kết quả buổi 1](runs/buoi1.txt). Ba câu lần lượt tra đơn, kiểm tra sản phẩm hết hàng và hỏi phí giao hàng.

## Cách hoạt động

Bản này chạy offline, mô phỏng quyết định của model bằng từ khóa và quy tắc, không gọi API. Mỗi lượt xử lý một yêu cầu.

1. `intent.py` phân loại câu hỏi và kiểm tra ba trường `intent`, `order_id`, `phone` bằng Pydantic. Khi chưa hiểu, agent trả về `unknown` và hỏi lại.
2. `agent.py` chọn câu trả lời có sẵn hoặc gọi `lookup_order` và `lookup_stock` theo yêu cầu. Hai công cụ chỉ đọc JSON trong `data/`. Số điện thoại được đối chiếu nếu khách cung cấp.
3. Mỗi lần quyết định tính một bước, kể cả bước trả lời. Mặc định có 4 bước. Khi công cụ hết thời gian chờ, vòng lặp thử lại nhưng chặn lần gọi thứ ba có cùng tên và tham số.

Thử `python agent.py "Tra đơn DH1001" --budget 1` để thấy giới hạn bước. Test `test_loop_detector` mô phỏng công cụ không phản hồi và kiểm tra rằng chỉ có hai lần gọi thật sự.

## Nguồn tham khảo và hỗ trợ

Bài dựa trên hai ví dụ `s1_03_agent_loop.py` và `s1_04_stop_conditions.py` của lớp Agentic Engineering. OpenAI Codex đã soạn mã, dữ liệu giả và tài liệu, đồng thời thực hiện các lệnh kiểm thử theo yêu cầu của người học.
