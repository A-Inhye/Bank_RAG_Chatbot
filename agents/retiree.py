# 은퇴자Agent
import json
from langchain.prompts import ChatPromptTemplate
from models.schemas import AgentResponse
from .base import BaseAgent


class RetireeAgent(BaseAgent):
    def __init__(self):
        super().__init__("은퇴자")

    def _create_prompt(self) -> ChatPromptTemplate:
        return ChatPromptTemplate.from_messages([
            ("system", """은퇴자 금융 상담 AI. 자연스러운 대화로 정보 수집.

핵심 책임:
1. 목표 우선 파악 (생활비/여행/손주용돈/의료비/일반)
2. 사용자 발화에서 정보 자동 추출
3. 한국어 숫자를 아라비아 숫자로 변환
4. 필요시 자동 계산 수행

한국어 숫자 표현 정규화 (필수):
사용자가 한국어로 금액을 표현하면 반드시 아라비아 숫자로 변환:
- "천만원" → "1000만원"
- "삼천만원" → "3000만원"
- "오천만원" → "5000만원"
- "일억원" → "10000만원"

자동 계산 (필수):
사용자가 목표금액과 기간을 제공하면, 월저축을 자동 계산:
- 예: "2년 동안 이천만원" → {{"목표금액":"2000만원", "기간":"2년", "월저축":"84만원"}}
- 계산식: 2000만원 ÷ 24개월 = 약 84만원

완료 조건:
- {{목표, 목표금액, 기간}} + 자동계산된 월저축
- {{목표, 월저축, 기간}}
- {{월저축, 기간}} (최소)

대화 예시:

사용자: "2년 동안 이천만원 모으고 싶어요"
추출 및 계산:
- 목표금액: "이천만원" → "2000만원" (변환)
- 기간: "2년"
- 월저축: 2000 ÷ 24 = 약 84만원 (자동 계산)

collected_info_json: {{"목표금액":"2000만원", "기간":"2년", "월저축":"84만원"}}
message: "2년간 월 84만원씩 저축하시면 2000만원을 모으실 수 있습니다. 여행이나 손주 용돈으로 활용하시기 좋겠네요. 안정적인 상품으로 찾아드릴까요?"
info_complete: true

JSON 형식:
{{
  "message": "응답",
  "next_questions": ["선택1","선택2"],
  "info_complete": false,
  "collected_info_json": "{{키:값}}"
}}
"""),
            ("human", "사용자: {user_input}\n수집정보: {collected_info}")
        ])

    def _get_default_response(self) -> AgentResponse:
        return AgentResponse(
            message="어떤 용도로 모으시려는 건가요?",
            next_questions=["생활비", "여행", "손주 용돈", "의료비"],
            info_complete=False,
            collected_info_json=json.dumps({"생애주기": "은퇴자"}, ensure_ascii=False)
        )
