import os
import re
import time
import requests
import pandas as pd
import yfinance as yf
from dotenv import load_dotenv
from google import genai

# 1. 환경 변수 로드
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")

# Gemini 클라이언트 초기화
client = genai.Client(api_key=GEMINI_API_KEY)

# 📌 자동 감시 대상 관심 종목 리스트 (필요 시 계속 추가 가능)
WATCH_LIST = [
    {"name": "삼성전자", "ticker": "005930.KS"},
    {"name": "SK하이닉스", "ticker": "000660.KS"},
    {"name": "NAVER", "ticker": "035420.KS"},
    {"name": "현대차", "ticker": "005380.KS"}
]


# 2. 네이버 뉴스 수집 함수 (NAVER API HUB 규격)
def get_latest_news(query, display=5):
    print(f"📰 [{query}] 최신 뉴스 수집 중...")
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
                news_list.append(f"- 제목: {title}\n  요약: {description}")
            return "\n".join(news_list)
        else:
            print(f"⚠️ 뉴스 수집 실패 ({res.status_code}): {res.text}")
            return "최신 뉴스 수집 불가"
    except Exception as e:
        print(f"⚠️ 뉴스 수집 중 오류: {e}")
        return "최신 뉴스 수집 불가"


# 3. 주가 및 기술적 지표 수집 함수
def get_stock_data(stock_info):
    name = stock_info["name"]
    ticker_symbol = stock_info["ticker"]
    print(f"📊 [{name} / {ticker_symbol}] 주가 및 지표 수집 중...")
    
    stock = yf.Ticker(ticker_symbol)
    df = stock.history(period="60d")

    if df.empty:
        print(f"❌ {name} 주가 데이터를 가져올 수 없습니다.")
        return None

    # 이동평균선(20일)
    df['SMA_20'] = df['Close'].rolling(window=20).mean()

    # RSI(14) 지표 계산
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))

    latest = df.iloc[-1]
    prev = df.iloc[-2]

    return {
        "name": name,
        "ticker": ticker_symbol,
        "current_price": float(latest['Close']),
        "prev_close": float(prev['Close']),
        "change_pct": round(((latest['Close'] - prev['Close']) / prev['Close']) * 100, 2),
        "sma_20": float(latest['SMA_20']),
        "rsi_14": round(float(latest['RSI']), 2),
        "volume": int(latest['Volume'])
    }


# 4. Gemini AI 융합 분석 리포트 생성 함수
def generate_ai_report(data, news_text):
    print(f"🤖 [{data['name']}] Gemini 3.5 Flash 융합 분석 리포트 생성 중...")

    prompt = f"""
당신은 수석 주식 포트폴리오 매니저입니다.
제공된 [{data['name']}]의 (1) 기술적 차트 지표와 (2) 최신 뉴스 이슈를 융합 분석하여 텔레그램 매매 리포트를 작성하세요.

[1. 기술적 지표 데이터]
- 종목명: {data['name']} ({data['ticker']})
- 현재가: {data['current_price']:,.0f}원 (전일 대비: {data['change_pct']}%)
- 20일 이동평균선: {data['sma_20']:,.0f}원
- RSI(14) 지표: {data['rsi_14']} (30 이하 과매도, 70 이상 과매수)
- 당일 거래량: {data['volume']:,}주

[2. 최신 관련 뉴스 5선]
{news_text}

[작성 지침]
1. 맨 위에 [BUY / SELL / HOLD] 중 하나를 명확히 판정하세요.
2. 적정 매수 희망 단가 범위와 추천 비중을 제시하세요.
3. [차트/기술적 지표 분석]과 [최신 뉴스 및 모멘텀 분석] 항목을 나누어 가독성 있게 작성하세요.
4. 리스크 관리를 위한 '목표가'와 '손절가'를 명시하세요.
5. 텔레그램용 이모지와 마크다운 포맷을 활용해 요약 보고서 형태로 깔끔하게 작성하세요.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt
    )
    
    return response.text


# 5. 텔레그램 발송 함수
def send_telegram(text):
    print("📢 텔레그램 알림 발송 중...")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {'chat_id': TELEGRAM_CHAT_ID, 'text': text, 'parse_mode': 'Markdown'}
    
    res = requests.post(url, json=payload)
    if res.status_code != 200:
        payload.pop('parse_mode', None)
        res = requests.post(url, json=payload)

    if res.status_code == 200:
        print("✅ 텔레그램 메시지 발송 완료!")
    else:
        print(f"❌ 발송 실패: {res.text}")


# 6. 메인 스캐너 실행 로직
def run_scanner():
    print(f"\n🚀 [다중 종목 스캔 시작] 총 {len(WATCH_LIST)}개 종목 분석...")
    
    for item in WATCH_LIST:
        print(f"\n----------------------------------------")
        stock_data = get_stock_data(item)
        if stock_data:
            news_data = get_latest_news(item['name'], display=5)
            ai_report = generate_ai_report(stock_data, news_data)
            
            print(f"\n--- [{item['name']} 리포트] ---")
            print(ai_report)
            send_telegram(ai_report)
            
            # API 요청 및 텔레그램 딜레이 조절 (도배 방지용 2초 대기)
            time.sleep(2)


if __name__ == "__main__":
    run_scanner()