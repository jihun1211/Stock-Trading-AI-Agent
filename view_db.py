import sqlite3
import pandas as pd

DB_NAME = "trading_agent.db"

def show_all_history():
    """DB에 저장된 전체 추천 내역을 정돈된 표 형태로 출력"""
    conn = sqlite3.connect(DB_NAME)
    
    query = """
        SELECT 
            id AS ID,
            timestamp AS '시간',
            stock_name AS '종목명',
            ticker AS '티커',
            recommendation AS '판정',
            printf('%,d원', CAST(price_at_recommendation AS INTEGER)) AS '추천가',
            rsi_at_recommendation AS 'RSI',
            status AS '상태'
        FROM recommendations 
        ORDER BY id DESC
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("📁 저장된 기록이 없습니다.")
        return

    print("\n=================================== 📊 AI 추천 DB 기록 ===================================")
    
    # 각 줄을 깔끔한 정렬 문자열로 변환 출력
    for idx, row in df.iterrows():
        print(f"[{row['ID']:02d}] {row['시간']} | {row['종목명']:<8} | {row['티커']:<9} | {row['판정']:<4} | {row['추천가']:>10} | RSI: {row['RSI']:<5.1f} | {row['상태']}")
    
    print("=========================================================================================\n")


if __name__ == "__main__":
    show_all_history()