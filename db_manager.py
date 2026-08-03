import sqlite3
from datetime import datetime

DB_NAME = "trading_agent.db"


def init_db():
    """데이터베이스 테이블 초기화"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            stock_name TEXT NOT NULL,
            ticker TEXT NOT NULL,
            recommendation TEXT NOT NULL,
            price_at_recommendation REAL NOT NULL,
            rsi_at_recommendation REAL,
            target_price REAL,
            stop_loss REAL,
            status TEXT DEFAULT 'OPEN'
        )
    """)
    conn.commit()
    conn.close()


def save_recommendation(stock_name, ticker, recommendation, current_price, rsi_14):
    """AI 추천 내역 DB 저장"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("""
        INSERT INTO recommendations 
        (timestamp, stock_name, ticker, recommendation, price_at_recommendation, rsi_at_recommendation)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (now_str, stock_name, ticker, recommendation, current_price, rsi_14))
    
    conn.commit()
    conn.close()
    print(f"💾 [{stock_name}] DB 저장 완료 ({recommendation} / {current_price:,.0f}원)")


def get_performance_summary():
    """DB에 저장된 전체 추천 내역 조회"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, timestamp, stock_name, recommendation, price_at_recommendation FROM recommendations ORDER BY id DESC LIMIT 10")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_all_recommendations():
    """DB 전체 데이터 조회 및 출력"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM recommendations ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()
    
    print("\n================ 🗄️ SQLite DB 누적 데이터 ================")
    for row in rows:
        print(f"[{row[0]}] {row[1]} | {row[2]} ({row[3]}) | 판정: {row[4]} | 현재가: {row[5]:,.0f}원 | RSI: {row[6]}")
    print("==========================================================\n")

if __name__ == "__main__":
    get_all_recommendations()