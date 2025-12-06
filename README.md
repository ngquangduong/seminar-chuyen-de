# Trợ lý Phân Loại Cảm Xúc Tiếng Việt

## 1. Tính năng chính

### Phân loại cảm xúc tiếng Việt
Sử dụng mô hình:
- Tokenizer: `vinai/phobert-base-v2`
- Fine-tuned model: `mr4/phobert-base-vi-sentiment-analysis`

### Chuẩn hóa văn bản tự động
Ứng dụng sửa các từ viết tắt: `ko → không`, `dc → được`, `rat → rất`, ...

### Lưu lịch sử bằng SQLite
- Tự tạo file: `sentiment_history.db`
- Lưu trữ văn bản gốc, nhãn cảm xúc, timestamp
- Hỗ trợ xem lịch sử, tải thêm, xóa toàn bộ

---

## 2. Cấu trúc dự án
```
project
 ├── README.md
 ├── main.py
 ├── sentiment_history.db
 └── requirements.txt
```

---

## 3. Cài đặt

### Bước 1: Cài đặt Python
Cài đặt Python ở trang web: https://www.python.org/

Yêu cầu: Python >= 3.9

### Bước 2: Cài đặt các thư viện

```bash
pip install streamlit pandas transformers torch sqlite3
```

---

## 4. Chạy ứng dụng
```bash
streamlit run main.py
```
Ứng dụng sẽ chạy tại:
**http://localhost:8501**

---

## 5. Giải thích mã nguồn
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
- Khung nhập văn bản
- Khu vực hiển thị kết quả
- Danh sách dữ liệu lưu trong CSDL + nút tải thêm dòng, xóa lịch sử

---

## 6. Hướng dẫn sử dụng
### 1) Nhập và phân loại văn bản
- Người dùng nhập văn bản tiếng Việt cần phân loại vào ô Nhập văn bản tiếng Việt cần phân loại.
- Sau đó nhấn nút Phân loại Cảm xúc.
- Kết quả: Ứng dụng sẽ hiển thị văn bản gốc kèm nhãn phân loại (Tích cực / Tiêu cực / Trung tính) và lưu thông tin vào CSDL.

### 2) Quản lý dữ liệu
- Ứng dụng tự động lưu trữ lịch sử phân loại trong tệp sentiment_history.db.
- Giao diện hiển thị bảng danh sách dữ liệu hiển thị 10 lịch sử dữ liệu ghi gần nhất.
- Sử dụng nút Tải thêm N dòng để xem thêm các bản ghi cũ hơn (tối đa 50 bản ghi mới nhất).
- Nút Xóa toàn bộ lịch sử cho phép xóa sạch tất cả dữ liệu đã lưu trong cơ sở dữ liệu (Lưu ý: hành động này không thể hoàn tác, người dùng cần cân nhắc trước khi xóa).

---
