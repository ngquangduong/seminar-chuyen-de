import streamlit as st
import sqlite3
import time
import pandas as pd
from transformers import pipeline, AutoModelForSequenceClassification, AutoTokenizer

DB_NAME = "sentiment_history.db"
DEFAULT_HISTORY_LIMIT = 10
LOAD_MORE_INCREMENT = 20
MAX_HISTORY_LOAD = 50
UNIFIED_COLOR = '#2196F3'
LABELS_MAP = {
    'LABEL_0': 'NEGATIVE',
    'LABEL_1': 'POSITIVE',
    'LABEL_2': 'NEUTRAL'
}
NORMALIZATION_DICT = {
    'ko': 'không', 'k': 'không', 'hk': 'không', 'kh': 'không', 'dc': 'được', 'đc': 'được', 
    'dt': 'điện thoại', 'j': 'gì', 'g': 'gì', 'b': 'bạn', 'm': 'mình', 'e': 'em', 
    'a': 'anh', 'r': 'rồi', 'lun': 'luôn', 'rat': 'rất', 'qá': 'quá', 'wa': 'quá',
    'vs': 'với', 'nhieu': 'nhiều', 'dzui': 'vui', 'iu': 'yêu'
}

# ---------------------- SQLite ----------------------
def init_db():
    """Khởi tạo CSDL và bảng."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sentiments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                sentiment TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)

def insert_sentiment(text, sentiment, raw_label):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "INSERT INTO sentiments (text, sentiment, timestamp) VALUES (?, ?, ?)",
            (text, sentiment, timestamp)
        )

def get_history(limit=None):
    """Lịch sử phân loại."""
    with sqlite3.connect(DB_NAME) as conn:
        query = "SELECT id, timestamp, text, sentiment FROM sentiments ORDER BY id DESC"
        if limit is not None:
            query += f" LIMIT {limit}"
        df = pd.read_sql_query(query, conn)
    return df

def get_total_records():
    """Tổng số bản ghi."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM sentiments")
        count = cursor.fetchone()[0]
    return count

def clear_all_history():
    """Xóa toàn bộ lịch sử CSDL và reset giới hạn hiển thị."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("DELETE FROM sentiments")
    st.session_state.history_limit = DEFAULT_HISTORY_LIMIT 
    st.rerun() 

# ------------------- Tiền xử lý ---------------------
def normalize_text(text):
    """Chuẩn hóa văn bản tiếng Việt."""
    text = text.lower()
    words = text.split()
    text = " ".join([NORMALIZATION_DICT.get(word, word) for word in words])
    for punc in [',', '.', '!', '?', ':', ';']:
        text = text.replace(punc, f' {punc} ')
    return " ".join(text.split())

# ------------------- Tải Mô hình Transformer --------------------------
@st.cache_resource
def load_model():
    BASE_TOKENIZER = "vinai/phobert-base-v2"
    FINETUNED_MODEL = "mr4/phobert-base-vi-sentiment-analysis"

    try:
        tokenizer = AutoTokenizer.from_pretrained(BASE_TOKENIZER)
        model = AutoModelForSequenceClassification.from_pretrained(FINETUNED_MODEL)

        sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model=model,
            tokenizer=tokenizer,
            max_length=256,
            truncation=True
        )
        return sentiment_pipeline

    except Exception as e:
        st.error(f"Lỗi khi tải mô hình: {e}")
        return None

# ------------- Khởi tạo và Tải mô hình ---------------
init_db()
if 'history_limit' not in st.session_state:
    st.session_state.history_limit = DEFAULT_HISTORY_LIMIT
sentiment_pipeline = load_model()

# --------------------- Giao diện -----------------
st.set_page_config(page_title="Trợ lý Phân loại Cảm xúc Tiếng Việt", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
    <style>
    .stDataFrame div[data-testid="stDataframe"] div[role="columnheader"],
    .stDataFrame div[data-testid="stDataframe"] div[role="cell"] {
        white-space: normal !important; word-break: break-all; overflow-wrap: break-word; padding: 8px 10px; 
    }
    [data-testid="stTextarea"] textarea {
        white-space: pre-wrap !important; word-wrap: break-word !important;
    }
    div.stButton button[kind="secondary"] {
         background-color: #D32F2F !important; color: white !important; border-color: #D32F2F !important;
    }
    div.stButton button[kind="secondary"]:hover { background-color: #F44336 !important; border-color: #F44336 !important; }
    div.stButton button[kind="primary"] {
         background-color: #4CAF50 !important; color: white !important; border-color: #4CAF50 !important;
    }
    div.stButton button[kind="primary"]:hover { background-color: #66BB6A !important; border-color: #66BB6A !important; }
    [data-testid="stFormSubmitButton"] > button {
        background-color: #673AB7 !important; color: white !important; border-color: #673AB7 !important; font-weight: bold !important;
    }
    [data-testid="stFormSubmitButton"] > button:hover { background-color: #5E35B1 !important; border-color: #5E35B1 !important; }
    </style>
    """, unsafe_allow_html=True)

st.markdown("<h1 style='text-align: center;'>TRỢ LÝ PHÂN LOẠI CẢM XÚC TIẾNG VIỆT</h1>", unsafe_allow_html=True)
st.markdown("---")

# -------------- Nhập văn bản và Kết quả -----------------
st.subheader("Nhập văn bản để phân loại cảm xúc")

with st.form("sentiment_form"):
    input_text = st.text_area(
        "Văn bản tiếng Việt cần phân loại:", key="text_input", height=150,
        placeholder="Nhập văn bản cần phân loại."
    )
    submitted = st.form_submit_button("Phân loại Cảm xúc", use_container_width=True)

if submitted: 
    if not sentiment_pipeline:
        st.error("Hệ thống chưa tải được mô hình NLP. Vui lòng thử làm mới trang.")
    elif len(input_text.strip()) < 5:
        st.warning("Văn bản quá ngắn. Vui lòng nhập tối thiểu 5 ký tự.")
    else:
        normalized_text = normalize_text(input_text)
        analysis_successful = True 
        
        with st.spinner('Đang phân tích cảm xúc...'):
            try:
                result = sentiment_pipeline(normalized_text)[0]
            except Exception as e:
                st.error(f"Lỗi khi chạy phân tích cảm xúc: {e}")
                analysis_successful = False

        if analysis_successful:
            raw_score_model = result['score'] 
            raw_label = result['label'] 
            sentiment_label = LABELS_MAP.get(raw_label, raw_label)

            # Hiển thị Kết quả
            st.subheader("Kết quả Phân loại")
            col_text, col_sentiment = st.columns([0.7, 0.3])

            with col_text:
                st.markdown("**Văn bản gốc:**")
                st.info(input_text) 

            with col_sentiment:
                st.markdown("**Phân loại:**")
                st.markdown(f"""
                    <div style="
                        background-color: {UNIFIED_COLOR}; color: white; padding: 10px; border-radius: 8px; 
                        text-align: center; font-weight: bold; font-size: 1.1em; min-height: 50px; 
                        display: flex; align-items: center; justify-content: center;
                        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
                    ">
                        {sentiment_label}
                    </div>
                """, unsafe_allow_html=True)
            
            # Lưu trữ Lịch sử
            insert_sentiment(input_text, sentiment_label, raw_label)
            st.session_state.history_update_trigger = time.time() 

st.markdown("---")

# ------------- Danh sách dữ liệu -------------------
st.subheader("Danh sách dữ liệu")

def load_more_data():
    """Hàm xử lý nút Tải thêm."""
    st.session_state.history_limit = min(st.session_state.history_limit + LOAD_MORE_INCREMENT, MAX_HISTORY_LOAD)
    st.rerun()

try:
    history_df = get_history(st.session_state.history_limit)
    total_records = get_total_records()
    
    if history_df.empty:
        st.info("Chưa có dữ liệu lịch sử nào được lưu trữ.")
    else:
        # Đổi tên cột và định dạng nhãn hiển thị
        history_df.columns = ['ID', 'Thời gian', 'Văn bản gốc', 'Nhãn cảm xúc']
        
        st.dataframe(
            history_df, use_container_width=True, hide_index=True,
            column_config={
                "ID": st.column_config.Column(width="small"), "Thời gian": st.column_config.Column(width="medium"),
                "Văn bản gốc": st.column_config.Column(width="large"), "Nhãn cảm xúc": st.column_config.Column(width="medium"),
            }
        )
        
        st.caption(f"Đang hiển thị {len(history_df)}/{total_records} bản ghi (Tối đa {MAX_HISTORY_LOAD} dòng mới nhất).")

        col_btn_load, col_btn_clear = st.columns([0.6, 0.4])
        
        with col_btn_load:
            if len(history_df) < total_records and len(history_df) < MAX_HISTORY_LOAD:
                lines_to_load = min(LOAD_MORE_INCREMENT, total_records - len(history_df), MAX_HISTORY_LOAD - len(history_df))
                st.button(
                    f"Tải thêm {lines_to_load} dòng", key="load_more", on_click=load_more_data, type="primary", use_container_width=True,
                    help=f"Tải thêm {lines_to_load} dòng mới nhất (Tối đa {MAX_HISTORY_LOAD} dòng)."
                )
            elif total_records > 0 and len(history_df) == total_records:
                 st.info("Đã tải toàn bộ lịch sử.")

        with col_btn_clear:
            st.button(
                "Xóa toàn bộ Lịch sử", key="delete_all_history", on_click=clear_all_history, type="secondary", use_container_width=True,
                help="Xóa vĩnh viễn tất cả các bản ghi trong cơ sở dữ liệu."
            )
            
except Exception as e:
    st.error(f"Lỗi khi tải lịch sử CSDL: {e}")