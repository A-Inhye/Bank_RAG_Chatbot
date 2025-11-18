from datetime import datetime
from typing import Dict
from fastapi import APIRouter, HTTPException
from models.schemas import ChatRequest, ChatResponse, ResetRequest
from services.graph import DynamicFinancialAdvisor

router = APIRouter()

# 세션 관리
sessions: Dict[str, DynamicFinancialAdvisor] = {}


def get_or_create_session(session_id: str) -> DynamicFinancialAdvisor:
    if session_id not in sessions:
        sessions[session_id] = DynamicFinancialAdvisor()
    return sessions[session_id]


@router.get("/")
async def root():
    return {
        "status": "ok",
        "message": "금융톡톡 API 서버 (Production v2.0)",
        "version": "2.0.0",
        "features": ["LangGraph", "RAG", "GPT-4o", "5 Agents", "LLM-based extraction"],
        "timestamp": datetime.now().isoformat()
    }


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        advisor = get_or_create_session(request.session_id)
        response = advisor.chat(request.user_message)

        return ChatResponse(
            message=response["message"],
            quick_replies=response["quick_replies"],
            생애주기=response["생애주기"],
            info_complete=response["info_complete"],
            collected_info=response.get("collected_info")
        )

    except Exception as e:
        print(f" 채팅 오류: {e}")
        raise HTTPException(status_code=500, detail=f"서버 오류: {str(e)}")


@router.post("/reset")
async def reset_session(request: ResetRequest):
    if request.session_id in sessions:
        sessions[request.session_id].reset()
    return {"status": "success", "message": "세션이 초기화되었습니다."}


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "sessions_count": len(sessions),
        "timestamp": datetime.now().isoformat()
    }


@router.get("/sessions")
async def list_sessions():
    return {
        "sessions": {
            sid: {
                "생애주기": advisor.current_agent,
                "info_complete": advisor.info_complete,
                "history_length": len(advisor.conversation_history)
            }
            for sid, advisor in sessions.items()
        }
    }
