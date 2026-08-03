import os
import csv
import pandas as pd
from datetime import datetime

# 엑셀/CSV 대시보드 파일 경로
CSV_FILE_PATH = "daily_ai_report_dashboard.csv"


def init_dashboard():
    """대시보드 CSV 파일 헤더 초기화"""
    if not os.path.exists(CSV_FILE_PATH):
        df = pd.DataFrame(columns=[
            "분석일시", "종목명", "티커", "AI판정", "추천가", "RSI", "핵심요약"
        ])
        df.to_csv(CSV_FILE_PATH, index=False, encoding="utf-8-sig")
        print(f"📄 [업무 대시보드] '{CSV_FILE_PATH}' 생성 완료!")


def append_to_dashboard(stock_name, ticker, recommendation, current_price, rsi_14, summary_text):
    """분석 결과를 업무 대시보드(CSV/엑셀)에 한 줄씩 자동 추가"""
    init_dashboard()
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # 요약 텍스트 줄바꿈 정리
    clean_summary = summary_text.replace("\n", " ")[:100] + "..."

    new_data = [
        now_str,
        stock_name,
        ticker,
        recommendation,
        f"{int(current_price):,}원",
        f"{rsi_14:.1f}",
        clean_summary
    ]

    with open(CSV_FILE_PATH, mode="a", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(new_data)

    print(f"📊 [업무 대시보드] [{stock_name}] 분석 결과 자동 기재 완료!")


if __name__ == "__main__":
    # 단독 테스트
    append_to_dashboard("삼성전자", "005930.KS", "BUY", 70000, 52.3, "20일선 지지 받고 있어 매수 추천함")