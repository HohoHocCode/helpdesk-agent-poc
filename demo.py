"""Chạy lại ba câu hỏi của buổi 1 và lưu đúng kết quả vừa chạy."""

from pathlib import Path

from agent import run

QUESTIONS = [
    "Đơn DH1001 của số 000 000 0001 tới đâu rồi?",
    "Sổ chấm bi SP02 còn hàng không?",
    "Phí giao hàng của tiệm bao nhiêu?",
]


if __name__ == "__main__":
    output = "\n\n".join(run(q) for q in QUESTIONS) + "\n"
    path = Path(__file__).resolve().parent / "runs" / "buoi1.txt"
    path.parent.mkdir(exist_ok=True)
    path.write_text(output, encoding="utf-8", newline="\n")
    print(output, end="")
