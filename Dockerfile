FROM python:3.11-slim

WORKDIR /app

# 의존성 설치
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 앱 소스 복사
COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY data/ ./data/

# 포트 노출 (Railway는 $PORT를 동적으로 할당)
EXPOSE 8000

# shell 형식으로 실행해야 $PORT 환경변수가 정상 치환됨
CMD uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}
