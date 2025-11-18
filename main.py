"""
금융톡톡 FastAPI 서버 (Production v2.0)

모듈화된 아키텍처:
- agents/     : 생애주기별 Agent 클래스들
- models/     : Pydantic 스키마 정의
- services/   : 비즈니스 로직 (의도 분류, RAG, LangGraph)
- api/        : FastAPI 라우터
- config.py   : 환경 변수 설정

실행 방법:
    python main.py
    또는
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import config
from api.routes import router

app = FastAPI(
    title="금융톡톡 API (Production v2.0)",
    description="LangGraph + RAG + GPT-4o 통합 금융 상담 API",
    version="2.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

if __name__ == "__main__":
    import uvicorn

    print(" 금융톡톡 FastAPI 서버 시작 (Production v2.0)")
    print(" 모듈화된 아키텍처")
    print(" LangGraph 워크플로우")
    print(" 5개 생애주기 Agent")
    print(" RAG 시스템 (ChromaDB)")
    print(" GPT-4o API")
    print(" LLM 기반 숫자 변환 및 계산")
    print(f" 로컬 주소: http://localhost:{config.PORT}")
    print(f" Android 에뮬레이터: http://10.0.2.2:{config.PORT}")
    print(f" API 문서: http://localhost:{config.PORT}/docs")
    print(" Flutter 앱에서 사용할 주소:")
    print(f"- 같은 컴퓨터의 에뮬레이터: http://10.0.2.2:{config.PORT}/chat")
    print("- 실제 휴대폰 (WiFi): http://203.244.146.45:8000/chat")

    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=config.PORT,
        reload=True
    )
