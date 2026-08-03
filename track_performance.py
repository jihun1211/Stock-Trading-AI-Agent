import sqlite3
import yfinance as yf
import requests
import os
from dotenv import load_dotenv

load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
DB_NAME = "trading_agent.db"

def track_and_report():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 미결제(OPEN) 상태인 추천 내역 조회
    cursor.execute("""
        SELECT id, stock_name, ticker, price_at_recommendation, timestamp 
        FROM recommendations 
        WHERE status = 'OPEN'
        ORDER BY id DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("🔍 추적할 OPEN 상태의 추천 내역이 없습니다.")
        return

    report_lines = ["📊 **[AI 추천 종목 실시간 성과 추적]**\n"]
    print("\n=================== 📈 AI 추천 성과 추적 결과 ===================")

    for row in rows:
        rec_id, name, ticker, buy_price, buy_time = row
        
        # 최신 주가 가져오기
        stock = yf.Ticker(ticker)
        df = stock.history(period="1d")
        
        if df.empty:
            continue

        current_price = float(df.iloc[-1]['Close'])
        # 수익률 계산 (%)
        return_pct = ((current_price - buy_price) / buy_price) * 100
        
        # 수익률에 따른 이모지 설정
        emoji = "🔴" if return_pct > 0 else "🔵" if return_pct < 0 else "⚪"
        
        line = f"{emoji} **{name}** ({ticker})\n- 추천일시: {buy_time}\n- 추천가: {buy_price:,.0f}원 ➔ 현재가: {current_price:,.0f}원\n- **수익률: {return_pct:+.2f}%**\n"
        report_lines.append(line)
        
        print(f"[{name}] 추천가: {buy_price:,.0f}원 | 현재가: {current_price:,.0f}원 | 수익률: {return_pct:+.2f}%")

    print("=================================================================\n")

    # 텔레그램 성과 보고서 전송
    full_report = "\n".join(report_lines)
    send_telegram(full_report)


def send_telegram(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {'chat_id': TELEGRAM_CHAT_ID, 'text': text, 'parse_mode': 'Markdown'}
    res = requests.post(url, json=payload)
    if res.status_code == 200:
        print("📢 텔레그램으로 성과 리포트 발송 완료!")


if __name__ == "__main__":
    track_and_report()