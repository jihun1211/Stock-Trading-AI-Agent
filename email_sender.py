import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

# 환경변수에서 이메일 설정 로드 (네이버 또는 구글 메일)
SMTP_SERVER = "smtp.gmail.com"  # 네이버 메일 사용 시 smtp.naver.com
SMTP_PORT = 587
SENDER_EMAIL = os.getenv("SENDER_EMAIL")        # 발신 이메일 주소
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")  # 앱 비밀번호
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL")    # 수신 이메일 주소


def send_daily_email_report(subject, body_text):
    """AI 통합 보고서 이메일 발송"""
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("⚠️ 이메일 계정 정보가 .env에 설정되지 않아 이메일 발송을 스킵합니다.")
        return

    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECEIVER_EMAIL
        msg['Subject'] = subject

        msg.attach(MIMEText(body_text, 'plain', 'utf-8'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
        server.quit()

        print(f"📧 [{RECEIVER_EMAIL}] 수신자에게 업무 보고서 이메일 자동 발송 성공!")
    except Exception as e:
        print(f"❌ 이메일 발송 실패: {e}")


if __name__ == "__main__":
    print("이메일 모듈 준비 완료 (발신/수신 주소 설정 후 가동)")