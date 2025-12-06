# 🧠 Trợ lý Phân Loại Cảm Xúc Tiếng Việt
Ứng dụng Streamlit dùng mô hình **PhoBERT-base-v2** (finetuned) để phân loại cảm xúc của văn bản tiếng Việt theo 3 nhãn:
**POSITIVE – NEGATIVE – NEUTRAL**.

Ứng dụng hỗ trợ:
- Nhập văn bản tiếng Việt và phân tích cảm xúc theo thời gian thực
- Tiền xử lý & chuẩn hóa ngôn ngữ (slang/teencode)
- Lưu lịch sử phân loại vào SQLite
- Tải thêm lịch sử & xóa toàn bộ lịch sử
- Hiển thị kết quả với giao diện đẹp, dễ dùng

---

## 📌 1. Tính năng chính

### ✔ Phân loại cảm xúc tiếng Việt
Sử dụng mô hình:
- Tokenizer: `vinai/phobert-base-v2`
- Fine-tuned model: `mr4/phobert-base-vi-sentiment-analysis`

### ✔ Chuẩn hóa văn bản tự động
Ứng dụng tự sửa các từ teencode/slang: `ko → không`, `dc → được`, `iu → yêu`, `lun → luôn`, ...

### ✔ Giao diện đẹp (Streamlit + CSS tùy chỉnh)
- Chia cột hiển thị kết quả
- Màu sắc đồng nhất
- Button tùy biến (primary/secondary)

### ✔ Lưu lịch sử bằng SQLite
- Tự tạo file: `sentiment_history.db`
- Lưu: văn bản gốc, nhãn cảm xúc, timestamp
- Hỗ trợ xem lịch sử, tải thêm, xóa toàn bộ

---

## 📂 2. Cấu trúc dự án
```
📁 project
 ├── README.md
 ├── app.py                 # File code Streamlit
 ├── sentiment_history.db   # SQLite DB (tự tạo)
 └── requirements.txt
```

---

## 🛠 3. Cài đặt

### Bước 1 — Tạo môi trường
```bash
python -m venv venv
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows
```

### Bước 2 — Cài thư viện
```bash
pip install streamlit pandas transformers sentencepiece torch
```

---

## ▶ 4. Chạy ứng dụng
```bash
streamlit run app.py
```
Ứng dụng sẽ chạy tại:
**http://localhost:8501**

---

## ⚙ 5. Giải thích mã nguồn
### 1) Xử lý cơ sở dữ liệu (SQLite)
- `init_db()` — tạo bảng
- `insert_sentiment()` — lưu dữ liệu
- `get_history()` — lấy lịch sử
- `get_total_records()` — đếm dòng
- `clear_all_history()` — xóa toàn bộ

### 2) Chuẩn hóa văn bản
`normalize_text()` chuẩn hóa tiếng Việt:
- Chuyển về chữ thường
- Thay thế teencode
- Chuẩn hóa dấu câu

### 3) Tải mô hình NLP
`load_model()` tải tokenizer & model, tạo `pipeline` phân loại cảm xúc.

### 4) Giao diện người dùng
Gồm 3 phần chính:
- Form nhập văn bản
- Khối hiển thị kết quả
- Lịch sử lưu trong CSDL + nút tải thêm, xóa lịch sử

---

## 📊 6. Ví dụ
**Input:**
```
Sản phẩm này dùng rất tốt, mình thích lắm!
```
**Output:**
```
POSITIVE
```

---

## 📦 7. requirements.txt (gợi ý)
```
streamlit>=1.32.0
pandas>=2.0.0
torch>=2.0.0
transformers>=4.40.0
sentencepiece
```

---

## ❤️ 8. Đóng góp
Mọi ý kiến cải tiến hoặc mở rộng mô hình đều được hoan nghênh.

