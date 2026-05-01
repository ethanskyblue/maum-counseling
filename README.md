# 🌙 마음이 (Maum-i) — AI 심리상담 에이전트

실제 심리상담 데이터 기반의 AI 챗봇입니다. Railway를 통해 24시간 서비스됩니다.

---

## 📁 프로젝트 구조

```
ai_counseling_app/
├── backend/
│   ├── main.py            # FastAPI 서버
│   ├── requirements.txt
│   └── __init__.py
├── frontend/
│   └── index.html         # 모바일 최적화 챗봇 UI
├── data/                  # 심리상담 데이터 (8개 파일)
│   ├── label_depression_merged.json
│   ├── label_anxiety_merged.json
│   ├── label_addiction_merged.json
│   ├── label_normal_merged.json
│   ├── resource_depression_merged.txt
│   ├── resource_anxiety_merged.txt
│   ├── resource_addiction_merged.txt
│   └── resource_normal_merged.txt
├── Dockerfile
├── railway.toml
└── .gitignore
```

---

## 🚀 배포 순서 (처음 한 번만)

### 1단계 — 데이터 파일 준비
`D:\AI_data` 에 있는 병합된 8개 파일을 이 프로젝트의 `data/` 폴더에 복사하세요.

### 2단계 — GitHub 업로드

```bash
# 이 폴더에서 터미널 열기 (Windows: 폴더 우클릭 → Git Bash Here)

git init
git add .
git commit -m "초기 배포: 마음이 AI 심리상담 에이전트"

# GitHub에서 새 저장소 생성 후 (예: maum-i-counseling)
git remote add origin https://github.com/[내 계정]/maum-i-counseling.git
git branch -M main
git push -u origin main
```

> 💡 GitHub 저장소는 **Private**으로 만드는 것을 권장합니다 (데이터 보호).

### 3단계 — Railway 배포

1. [railway.app](https://railway.app) 접속 → **GitHub로 로그인**
2. **New Project** → **Deploy from GitHub repo** 선택
3. 방금 만든 저장소(`maum-i-counseling`) 선택
4. 자동으로 Dockerfile 감지 후 빌드 시작

### 4단계 — 환경 변수 설정 (필수!)

Railway 대시보드 → 서비스 클릭 → **Variables** 탭:

| 변수명 | 값 |
|--------|-----|
| `ANTHROPIC_API_KEY` | `sk-ant-...` (Anthropic API 키) |

> Anthropic API 키 발급: [console.anthropic.com](https://console.anthropic.com)

### 5단계 — 도메인 확인

Railway 대시보드 → **Settings** → **Domains** → 자동 생성된 URL 확인  
예: `https://maum-i-counseling-production.up.railway.app`

이 URL을 휴대폰 브라우저에서 열면 됩니다! 🎉

---

## 📱 앱 홈 화면 추가 (선택)

### Android
1. Chrome에서 URL 열기
2. 메뉴(⋮) → **홈 화면에 추가**

### iPhone
1. Safari에서 URL 열기
2. 공유(□↑) → **홈 화면에 추가**

---

## 🔄 코드 업데이트 방법

```bash
git add .
git commit -m "업데이트 내용"
git push
```
GitHub에 push하면 Railway가 자동으로 재배포합니다.

---

## 🆘 위기 상담 연락처

- 자살예방상담전화: **1393** (24시간, 무료)
- 정신건강위기상담전화: **1577-0199** (24시간)
- 청소년상담전화: **1388** (24시간)

---

## ⚠️ 주의사항

- 이 앱은 전문 의료 서비스를 대체하지 않습니다
- 심각한 정신건강 위기 시 반드시 전문가 상담을 받으세요
- 데이터 파일에는 실제 상담 정보가 포함되어 있으므로 저장소를 **Private**으로 유지하세요
