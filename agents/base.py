import json
from abc import ABC, abstractmethod
from typing import Dict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from models.schemas import AgentResponse


def check_completion(collected_info: dict) -> bool:
    """
    정보 수집 완료 여부 체크

    완료 조건:
    - Rule 1: {목표, 목표금액, 기간}
    - Rule 2: {목표, 월저축, 기간}
    - Rule 3 (최소): {월저축, 기간}
    """
    # Rule 1: 목표 + 목표금액 + 기간
    if all(k in collected_info for k in ["목표", "목표금액", "기간"]):
        return True

    # Rule 2: 목표 + 월저축 + 기간
    if all(k in collected_info for k in ["목표", "월저축", "기간"]):
        return True

    # Rule 3: 월저축 + 기간 (최소)
    if all(k in collected_info for k in ["월저축", "기간"]):
        return True

    return False


class BaseAgent(ABC):
    def __init__(self, 생애주기: str):
        self.생애주기 = 생애주기
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.7)
        self.prompt = self._create_prompt()

    @abstractmethod
    def _create_prompt(self) -> ChatPromptTemplate:
        pass

    @abstractmethod
    def _get_default_response(self) -> AgentResponse:
        pass

    def chat(self, user_input: str, collected_info: Dict = None) -> AgentResponse:
        if collected_info is None:
            collected_info = {}

        try:
            response = self.llm.invoke(
                self.prompt.format_messages(
                    user_input=user_input,
                    collected_info=json.dumps(collected_info, ensure_ascii=False)
                ),
                response_format={"type": "json_object"}
            )

            result = json.loads(response.content)
            agent_response = AgentResponse(**result)

            print(f" [{self.생애주기}Agent] 추출: {agent_response.collected_info}")

            # 완료 조건 체크
            updated_info = agent_response.collected_info
            is_complete = check_completion(updated_info)

            if is_complete and not agent_response.info_complete:
                print("[완료] 정보 수집 완료")
                agent_response.info_complete = True

            return agent_response

        except Exception as e:
            print(f" [{self.생애주기}Agent] 오류: {e}")
            return self._get_default_response()
