import os, dotenv
from google import genai

dotenv.load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 사용 가능한 모든 모델 이름 출력
for m in client.models.list():
    print(m.name)