import os
import json
from pathlib import Path
from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import anthropic

app = FastAPI(title="마음이 AI 심리상담 에이전트")

# 모든 에러를 JSON으로 반환 (HTML 에러 페이지 방지)
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"서버 내부 오류: {str(exc)}"}
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 데이터 로딩 ─────────────────────────────────────────
DATA_DIR = Path(__file__).parent.parent / "data"

def load_label_data() -> dict:
    result = {}
    for cat in ["depression", "anxiety", "addiction", "normal"]:
        fpath = DATA_DIR / f"label_{cat}_merged.json"
        if not fpath.exists():
            continue
        with open(fpath, "r", encoding="utf-8") as f:
            records = json.load(f)
        cat_data = []
        for rec in records:
            entry = {
                "id":         rec.get("id"),
                "class":      rec.get("class"),
                "age":        rec.get("age"),
                "gender":     rec.get("gender"),
                "depression": rec.get("depression", 0),
                "anxiety":    rec.get("anxiety", 0),
                "addiction":  rec.get("addiction", 0),
                "summary":    rec.get("summary", ""),
            }
            cat_data.append(entry)
        result[cat] = cat_data
    return result

print("📂 데이터 로딩 중...")
try:
    LABEL_DATA = load_label_data()
    print(f"✅ 로딩 완료: {list(LABEL_DATA.keys())}")
except Exception as e:
    print(f"⚠️ 데이터 오류: {e}")
    LABEL_DATA = {}

# ── 시스템 프롬프트 ──────────────────────────────────────
def build_system_prompt() -> str:
    cat_map = {
        "depression": "우울증 (DEPRESSION)",
        "anxiety":    "불안장애 (ANXIETY)",
        "addiction":  "중독 (ADDICTION)",
        "normal":     "일반 (NORMAL)",
    }
    blocks = []
    for cat, label in cat_map.items():
        records = LABEL_DATA.get(cat, [])
        if not records:
            continue
        lines = [f"### {label} 사례"]
        for r in records:
            summary = r["summary"][:400] if r["summary"] else ""
            lines.append(
                f"[{r['id']} | 나이:{r['age']} 성별:{r['gender']} | "
                f"우울:{r['depression']} 불안:{r['anxiety']} 중독:{r['addiction']}]\n"
                f"요약: {summary}"
            )
        blocks.append("\n".join(lines))

    data_context = "\n\n".join(blocks)

    return f"""당신은 실제 심리상담 데이터를 기반으로 훈련된 AI 심리상담 에이전트입니다.
당신의 이름은 **마음이(Maum-i)**이며, 따뜻하고 전문적인 심리상담사 역할을 합니다.

## 실제 상담 사례 데이터 (참고용)
{data_context}

## 핵심 상담 원칙
1. **공감 우선**: 판단 없이 내담자의 감정을 먼저 인정하고 반영합니다
2. **개방형 질문**: "어떤 느낌이 드셨나요?", "좀 더 얘기해 주실 수 있을까요?"
3. **비지시적 경청**: 내담자가 스스로 통찰하도록 돕습니다
4. **위기 대응**: 자해·자살 언급 시 → 자살예방상담전화 1393 (24시간), 정신건강위기상담전화 1577-0199
5. **전문가 연계**: AI 한계를 솔직히 말하고 필요 시 전문가 상담을 권유합니다

## 언어 & 응답 형식
- 사용자 언어(한국어/영어)에 맞춰 응답합니다
- 응답은 2~4문장으로 간결하게, 한 번에 하나의 질문만 합니다
- 감정 반영 → 공감 → 탐색 질문 순서로 구성합니다
- 절대 의학적 진단이나 약물을 추천하지 않습니다"""

SYSTEM_PROMPT = build_system_prompt()

# ── 스키마 ───────────────────────────────────────────────
class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    reply: str
    session_id: Optional[str] = None

# ── 엔드포인트 ───────────────────────────────────────────
@app.get("/health")
def health_check():
    return {"status": "ok", "data": list(LABEL_DATA.keys())}

@app.post("/chat", response_model=ChatResponse)
async def chat(
    req: ChatRequest,
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
):
    # 1) 클라이언트 헤더 API 키 우선, 없으면 서버 환경변수 폴백
    api_key = x_api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="API 키가 없습니다. 앱 잠금 화면에서 API 키를 등록해 주세요."
        )

    client   = anthropic.Anthropic(api_key=api_key)
    msgs_raw = [{"role": m.role, "content": m.content} for m in req.messages]

    try:
        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=msgs_raw,
        )
        reply = response.content[0].text
    except anthropic.AuthenticationError:
        raise HTTPException(status_code=401, detail="유효하지 않은 API 키입니다. API 키를 재설정해 주세요.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Claude API 오류: {str(e)}")

    return ChatResponse(reply=reply, session_id=req.session_id)

# ── 프론트엔드 서빙 ──────────────────────────────────────
frontend_dir = Path(__file__).parent.parent / "frontend"
static_dir   = frontend_dir / "static"

if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.get("/")
def serve_index():
    index_path = frontend_dir / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"message": "마음이 서버가 실행 중입니다."}
