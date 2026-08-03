import os
import re
import time
import requests
import yfinance as yf
from datetime import datetime
from dotenv import load_dotenv
from google import genai

import db_manager
import sheet_manager
import email_sender

# 1. 환경 변수 및 초기화
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")

db_manager.init_db()
client = genai.Client(api_key=GEMINI_API_KEY)

WATCH_LIST = [
    {"name": "삼성전자", "ticker": "005930.KS"},
    {"name": "SK하이닉스", "ticker": "000660.KS"},
    {"name": "NAVER", "ticker": "035420.KS"}
]


def get_latest_news(query, display=3):
    url = "https://naverapihub.apigw.ntruss.com/search/v1/news"
    headers = {
        "X-NCP-APIGW-API-KEY-ID": NAVER_CLIENT_ID,
        "X-NCP-APIGW-API-KEY": NAVER_CLIENT_SECRET
    }
    params = {"query": query, "display": display, "sort": "date"}
    try:
        res = requests.get(url, headers=headers, params=params)
        if res.status_code == 200:
            items = res.json().get('items', [])
            news_list = []
            for item in items:
                title = re.sub('<[^<]+?>', '', item['title'])
                description = re.sub('<[^<]+?>', '', item['description'])
                news_list.append(f"- {title}: {description}")
            return "\n".join(news_list)
        return "뉴스 수집 불가"
    except Exception:
        return "뉴스 수집 불가"


def get_stock_data(stock_info):
    stock = yf.Ticker(stock_info["ticker"])
    df = stock.history(period="60d")
    if df.empty:
        return None

    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))

    latest = df.iloc[-1]
    prev = df.iloc[-2]

    return {
        "name": stock_info["name"],
        "ticker": stock_info["ticker"],
        "current_price": float(latest['Close']),
        "change_pct": round(((latest['Close'] - prev['Close']) / prev['Close']) * 100, 2),
        "sma_20": float(latest['SMA_20']),
        "rsi_14": round(float(latest['RSI']), 2),
        "volume": int(latest['Volume'])
    }


def generate_ai_report(data, news_text):
    prompt = f"""
당신은 전문 주식 리서치 에이전트입니다. [{data['name']}]의 차트 지표와 최신 뉴스를 바탕으로 판정 및 리포트를 작성하세요.

[종목 기본 정보]
- 종목명: {data['name']} ({data['ticker']})
- 현재가: {data['current_price']:,.0f}원 ({data['change_pct']}%)
- RSI(14): {data['rsi_14']}

[뉴스 데이터]
{news_text}

[작성 지침]
1. 답변 최상단 첫 줄에 **[BUY]**, **[SELL]**, **[HOLD]** 중 하나를 단독으로 명시하세요.
2. 이어서 '핵심 분석 요약 3줄'과 '세부 분석 리포트'를 작성하세요.
3. 중복되는 인사말이나 제목 헤더는 출력하지 마세요. 바로 분석 내용부터 시작하세요.
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt
    )
    return response.text


def send_telegram(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {'chat_id': TELEGRAM_CHAT_ID, 'text': text, 'parse_mode': 'Markdown'}
    requests.post(url, json=payload)


def run_total_automation():
    print("🚀 [통합 AI 업무 자동화 파이프라인 가동]")
    summary_email_content = []

    for item in WATCH_LIST:
        stock_data = get_stock_data(item)
        if stock_data:
            news_data = get_latest_news(item['name'])
            ai_raw_report = generate_ai_report(stock_data, news_data)

            # 1. 판정 추출 (BUY, SELL, HOLD)
            recommendation = "HOLD"
            if "[BUY]" in ai_raw_report or "BUY" in ai_raw_report[:50]:
                recommendation = "BUY"
            elif "[SELL]" in ai_raw_report or "SELL" in ai_raw_report[:50]:
                recommendation = "SELL"

            # 2. 상단 헤더 자동 조립 (종목명/티커/일시/판정)
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            formatted_header = f"📌 **[{stock_data['name']} ({stock_data['ticker']}) AI 리포트]**\n🗓️ 일시: {now_str}\n🏷️ 판정: **[{recommendation}]**\n\n"
            
            # AI 본문 첫 줄의 [BUY]/[SELL]/[HOLD] 태그 정제하여 중복 제거
            clean_ai_report = re.sub(r'^\s*\*?\*?\[?(BUY|SELL|HOLD)\]?\*?\*?\s*', '', ai_raw_report).strip()
            
            # 최종 완성 메시지
            final_full_message = formatted_header + clean_ai_report

            # 3. DB 저장
            db_manager.save_recommendation(
                stock_data['name'], stock_data['ticker'], recommendation,
                stock_data['current_price'], stock_data['rsi_14']
            )

            # 4. 대시보드(엑셀/CSV) 자동 기록
            sheet_manager.append_to_dashboard(
                stock_data['name'], stock_data['ticker'], recommendation,
                stock_data['current_price'], stock_data['rsi_14'], clean_ai_report
            )

            # 5. 텔레그램 실시간 알림 발송
            send_telegram(final_full_message)

            # 6. 이메일 종합 보고서용 누적
            summary_email_content.append(final_full_message)
            time.sleep(1)

    # 7. 장 마감 종합 이메일 보고서 발송
    email_body = "\n\n==================================================\n\n".join(summary_email_content)
    email_sender.send_daily_email_report("📊 [AI 업무 자동화] 일일 주식 모니터링 종합 보고서", email_body)

    print("\n✅ 전체 파이프라인(수집 ➔ 분석 ➔ DB ➔ 대시보드 ➔ 텔레그램 ➔ 이메일) 실행 완료!")


if __name__ == "__main__":
    run_total_automation()