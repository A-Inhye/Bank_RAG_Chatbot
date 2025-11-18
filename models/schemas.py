import json
from typing import Dict, List, Optional, Literal
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    user_message: str
    session_id: Optional[str] = "default"


class ChatResponse(BaseModel):
    message: str
    quick_replies: List[str]
    생애주기: Optional[str] = None
    info_complete: bool
    collected_info: Optional[Dict] = None


class ResetRequest(BaseModel):
    session_id: str = "default"

class IntentClassification(BaseModel):
    intent: Literal["프로필_파악", "상품_검색", "추천_요청", "일반_질문", "추가_정보"]
    생애주기: Literal["대학생", "사회초년생", "직장인", "군인", "은퇴자", "미상"]
    신뢰도: float = Field(ge=0.0, le=1.0)
    근거: str


class AgentResponse(BaseModel):
    message: str
    next_questions: List[str]
    info_complete: bool
    collected_info_json: str

    @property
    def collected_info(self) -> dict:
        try:
            return json.loads(self.collected_info_json)
        except:
            return {}
