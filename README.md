# 금융톡톡 FastAPI 서버 (Production v2.0)

LangGraph + RAG + GPT-4o 완전 통합 금융 상담 API - 모듈화된 아키텍처

## 프로젝트 구조

```
langgraph_production/
├── main.py                    # FastAPI 앱 진입점
├── config.py                  # 환경 변수 설정
├── requirements.txt           # 의존성
├── .env.example               # 환경 변수 템플릿
├── README.md                  # 이 파일
│
├── models/                    # Pydantic 스키마
│   ├── __init__.py
│   └── schemas.py            # API 요청/응답 모델
│
├── agents/                    # 생애주기별 Agent
│   ├── __init__.py
│   ├── base.py               # BaseAgent (추상 클래스)
│   ├── student.py            # 대학생Agent
│   ├── young_professional.py # 사회초년생Agent
│   ├── professional.py       # 직장인Agent
│   ├── military.py           # 군인Agent
│   └── retiree.py            # 은퇴자Agent
│
├── services/                  # 비즈니스 로직
│   ├── __init__.py
│   ├── intent_classifier.py  # 의도 분류
│   ├── rag.py                # RAG 시스템 (ChromaDB)
│   └── graph.py              # LangGraph 워크플로우
│
└── api/                       # FastAPI 라우터
    ├── __init__.py
    └── routes.py             # API 엔드포인트
```

## 주요 특징

### 아키텍처
- ✅ **모듈화된 설계**: Agent, Service, API 계층 분리
- ✅ **확장 가능**: 새로운 Agent 추가 용이
- ✅ **유지보수성**: 각 모듈이 독립적으로 관리됨
- ✅ **테스트 용이**: 단위 테스트 작성 가능

### 기능
- ✅ **5개 생애주기별 Agent**: 대학생, 사회초년생, 직장인, 군인, 은퇴자
- ✅ **LangGraph 워크플로우**: 의도 분류 → Agent → RAG 추천
- ✅ **ChromaDB RAG 시스템**: KURE-v1 임베딩 + 금융상품 검색
- ✅ **GPT-4o 기반**: 자연어 이해 및 생성
- ✅ **LLM 기반 처리**:
  - 한국어 숫자 변환 ("천만원" → "1000만원")
  - 자동 계산 (목표금액 + 기간 → 월저축)
- ❌ **정규식 제거**: `extract_months`, `extract_amount` 함수 삭제

## 설치

```bash
cd "langgraph_production"
pip install -r requirements.txt
```

## 환경 변수 설정

`.env` 파일 생성:

```bash
cp .env.example .env
```

`.env` 파일 편집:

```bash
OPENAI_API_KEY=sk-proj-your-actual-key-here
CHROMA_PERSIST_DIRECTORY=Z:\차경애 교수 연구실\박인혜\25년도 2학기 X+AI 크루\임베딩
CHROMA_COLLECTION_NAME=NH_KB_SH_bank
EMBEDDING_MODEL=nlpai-lab/KURE-v1
HOST=0.0.0.0
PORT=8000
```

## 실행

```bash
python main.py
```

또는

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API 문서

서버 실행 후 다음 주소에서 Swagger UI 확인:

- **로컬**: http://localhost:8000/docs
- **네트워크**: http://[컴퓨터IP]:8000/docs

## 엔드포인트

### 1. 채팅 (`POST /chat`)

**요청:**
```json
{
  "user_message": "사회초년생이고 3년 동안 천만원 모으고 싶어요",
  "session_id": "user123"
}
```

**응답:**
```json
{
  "message": "3년간 월 28만원씩 저축하면 1000만원을 모을 수 있어요!",
  "quick_replies": ["전월세", "결혼 준비", "비상금"],
  "생애주기": "사회초년생",
  "info_complete": true,
  "collected_info": {
    "목표금액": "1000만원",
    "기간": "3년",
    "월저축": "28만원"
  }
}
```

### 2. 세션 초기화 (`POST /reset`)

```json
{
  "session_id": "user123"
}
```

### 3. 서버 상태 (`GET /health`)

```json
{
  "status": "healthy",
  "sessions_count": 5,
  "timestamp": "2025-01-18T10:30:00"
}
```

### 4. 세션 목록 (`GET /sessions`)

디버깅용 - 현재 활성 세션 정보

## 모듈 설명

### `models/schemas.py`
- Pydantic 모델 정의
- API 요청/응답 스키마
- LangChain 스키마 (IntentClassification, AgentResponse)

### `agents/base.py`
- BaseAgent 추상 클래스
- `check_completion()`: 정보 수집 완료 여부 체크
- 모든 Agent의 공통 로직

### `agents/student.py` (및 기타 Agent들)
- 각 생애주기별 Agent 구현
- `_create_prompt()`: 프롬프트 정의
- `_get_default_response()`: 오류 시 기본 응답

### `services/intent_classifier.py`
- GPT-4o-mini 기반 의도 분류
- 생애주기 자동 탐지

### `services/rag.py`
- ChromaDB 초기화 및 관리
- 문서 검색
- GPT-4o 기반 상품 추천 생성

### `services/graph.py`
- LangGraph 워크플로우 정의
- 노드: 의도 분류 → Agent → RAG
- DynamicFinancialAdvisor 클래스

### `api/routes.py`
- FastAPI 엔드포인트 정의
- 세션 관리

## 새로운 Agent 추가 방법

1. `agents/new_agent.py` 생성:
```python
from .base import BaseAgent

class NewAgent(BaseAgent):
    def __init__(self):
        super().__init__("새생애주기")

    def _create_prompt(self):
        # 프롬프트 정의
        pass

    def _get_default_response(self):
        # 기본 응답 정의
        pass
```

2. `agents/__init__.py`에 추가:
```python
from .new_agent import NewAgent

def get_agent(생애주기: str):
    agents = {
        ...
        "새생애주기": NewAgent,
    }
```

3. `models/schemas.py`에 생애주기 추가:
```python
생애주기: Literal["대학생", ..., "새생애주기", "미상"]
```

## Flutter 앱 연동

### Android 에뮬레이터
```dart
static const String baseUrl = 'http://10.0.2.2:8000';
```

### 실제 휴대폰 (WiFi)
```dart
static const String baseUrl = 'http://203.244.146.45:8000';
```

### AndroidManifest.xml
```xml
<application android:usesCleartextTraffic="true">
```

## 테스트

### Swagger UI에서 테스트

http://localhost:8000/docs 접속 후:

**시나리오 1: 한국어 숫자 변환**
```json
{
  "user_message": "사회초년생이고 3년 동안 천만원 모으고 싶어요",
  "session_id": "test1"
}
```

**기대 결과**:
- "천만원" → "1000만원" 변환
- 월저축 28만원 자동 계산
- `info_complete: true`

## 트러블슈팅

### ModuleNotFoundError

프로젝트 루트 디렉토리에서 실행:
```bash
cd "/mnt/c/Users/User/X+AI 크루 금융상품 챗봇/langgraph_production"
python main.py
```

### ChromaDB 로드 실패

`.env` 파일에서 `CHROMA_PERSIST_DIRECTORY` 경로 확인

### ImportError

```bash
pip install -r requirements.txt
```

## 버전 히스토리

### v2.0 (현재)
- ✅ 모듈화된 아키텍처
- ✅ BaseAgent 추상 클래스
- ✅ 서비스 계층 분리
- ✅ LLM 기반 숫자 변환 및 계산
- ❌ 정규식 함수 제거

### v1.0
- ✅ 단일 파일 구조 (950+ 라인)
- ❌ 유지보수 어려움
- ❌ 정규식 기반 추출
