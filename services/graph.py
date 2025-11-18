from typing import TypedDict, Dict, List, Optional
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from agents import get_agent
from .intent_classifier import IntentClassifier
from .rag import RAGService


# LangGraph 상태
class DynamicGraphState(TypedDict):
    user_message: str
    conversation_history: List[Dict[str, str]]
    intent: Optional[str]
    생애주기: Optional[str]
    신뢰도: float
    current_agent: Optional[str]
    collected_info: Dict[str, str]
    info_complete: bool
    bot_message: str
    quick_replies: List[str]
    retrieved_documents: List[Dict]
    final_recommendation: Optional[str]


# 노드 함수들
def intent_classification_node(state):
    classifier = IntentClassifier()
    result = classifier.classify(state["user_message"])
    state["intent"] = result.intent
    state["생애주기"] = result.생애주기
    state["신뢰도"] = result.신뢰도
    print(f"[의도] {result.intent} | {result.생애주기}")
    return state


def lifecycle_agent_node(state):
    생애주기 = state.get("current_agent") or state.get("생애주기")

    if 생애주기 == "미상":
        state["bot_message"] = "상황을 더 자세히 알려주세요"
        state["quick_replies"] = ["대학생", "직장인", "군인"]
        state["info_complete"] = False
        return state

    agent = get_agent(생애주기)
    state["current_agent"] = 생애주기
    response = agent.chat(state["user_message"], state.get("collected_info", {}))

    state["bot_message"] = response.message
    state["quick_replies"] = response.next_questions
    state["info_complete"] = response.info_complete
    state["collected_info"] = response.collected_info
    print(f"[Agent] {생애주기} | 완료: {response.info_complete}")
    return state


def rag_search_node(state):
    print("="*70)
    print("[RAG 상품 추천 시작]")

    생애주기 = state.get("current_agent") or state.get("생애주기") or "일반"
    collected = state.get("collected_info", {})

    rag_service = RAGService()
    recommendation = rag_service.generate_recommendation(생애주기, collected)

    state["final_recommendation"] = recommendation
    state["bot_message"] = recommendation
    state["quick_replies"] = ["더 자세히", "다른 상품", "새 상담"]

    print("[RAG 완료]\n")
    return state


def general_qa_node(state):
    print("="*70)
    print("[일반 QA 시작]")

    user_message = state["user_message"]

    # 일반 금융 QA LLM
    llm = ChatOpenAI(model="gpt-4o", temperature=0.3)

    rag_service = RAGService()
    rag_context = ""

    if rag_service.retriever:
        try:
            docs = rag_service.retriever.get_relevant_documents(user_message)
            if docs:
                print(f"[RAG 문서 검색] {len(docs)}개 발견")
                rag_context = "\n".join([
                    f"- {doc.metadata.get('product_name', 'Unknown')}: {doc.page_content[:200]}"
                    for doc in docs[:3]
                ])
        except Exception as e:
            print(f" RAG 검색 실패 (무시): {e}")

    # 프롬프트
    prompt = ChatPromptTemplate.from_template(
        """당신은 친절하고 전문적인 금융 상담 AI 어시스턴트 금톡이입니다.

역할:
- 금융 용어, 상품, 이자율, 제도 등 다양한 금융 질문에 명확하게 답변
- 사용자가 이해하기 쉽도록 설명
- 필요시 예시나 비유를 들어 친절하게 안내
- 추가 질문을 유도하여 대화 지속

대답 스타일:
- 간결하지만 충분한 정보 제공
- 전문 용어는 쉽게 풀어서 설명
- 이모지는 사용하지 않음
- 존댓말 사용

사용 가능한 상품 정보 (RAG 검색 결과):
{rag_context}

사용자 질문:
{user_message}

답변 지침:
1. 위 상품 정보가 있다면 활용하여 구체적으로 답변
2. 상품 정보가 없거나 일반 질문이라면 금융 전문 지식으로 답변
3. 명확하고 이해하기 쉽게 설명
4. 필요시 "더 자세한 상품 추천을 원하시면 저축 목표를 알려주세요" 같은 안내 추가

답변:"""
    )

    chain = prompt | llm | StrOutputParser()

    try:
        response = chain.invoke({
            "user_message": user_message,
            "rag_context": rag_context if rag_context else "없음 - 일반 금융 지식으로 답변"
        })

        state["bot_message"] = response
        state["quick_replies"] = ["상품 추천 받기", "다른 질문", "처음부터"]

        print(f"[일반 QA 완료] {len(response)}자 답변")

    except Exception as e:
        print(f" 일반 QA 오류: {e}")
        state["bot_message"] = "죄송합니다. 잠시 후 다시 시도해주세요."
        state["quick_replies"] = ["다시 시도"]

    return state


# 라우팅 함수들
def route_by_intent(state):
    intent = state.get("intent")
    collected_info = state.get("collected_info", {})

    print(f"[라우팅] 의도: {intent}")

    if intent == "일반_질문":
        print("  → general_qa_node (일반 질문 답변)")
        return "general_qa"

    elif intent == "상품_검색":
        has_info = bool(collected_info and len(collected_info) >= 2)
        if has_info:
            print("  → rag_search (정보 있음, 상품 검색)")
            return "rag_search"
        else:
            print("  → lifecycle_agent (정보 수집 필요)")
            return "lifecycle_agent"

    elif intent == "추천_요청":
        has_info = bool(collected_info and len(collected_info) >= 2)
        if has_info:
            print("  → rag_search (정보 있음)")
            return "rag_search"
        else:
            print("  → lifecycle_agent (정보 수집 필요)")
            return "lifecycle_agent"

    else:
        print("  → lifecycle_agent (정보 수집)")
        return "lifecycle_agent"


def should_continue_agent(state):
    """Agent 계속 여부"""
    return "rag_search" if state.get("info_complete") else "end"


# LangGraph 생성
def create_dynamic_graph():
    workflow = StateGraph(DynamicGraphState)

    workflow.add_node("intent_classification", intent_classification_node)
    workflow.add_node("lifecycle_agent", lifecycle_agent_node)
    workflow.add_node("rag_search", rag_search_node)
    workflow.add_node("general_qa", general_qa_node)  

    workflow.set_entry_point("intent_classification")

    workflow.add_conditional_edges(
        "intent_classification",
        route_by_intent,
        {
            "lifecycle_agent": "lifecycle_agent",  # 정보 수집
            "rag_search": "rag_search",            # 상품 검색/추천
            "general_qa": "general_qa"             # 일반 질문
        }
    )

    workflow.add_conditional_edges(
        "lifecycle_agent",
        should_continue_agent,
        {"rag_search": "rag_search", "end": END}
    )

    # 종료 엣지
    workflow.add_edge("rag_search", END)
    workflow.add_edge("general_qa", END)

    return workflow.compile()


# 메인 상담 시스템 

class DynamicFinancialAdvisor:
    def __init__(self):
        self.graph = create_dynamic_graph()
        self.conversation_history = []
        self.current_agent = None
        self.collected_info = {}
        self.info_complete = False

    def chat(self, user_message: str) -> dict:
        self.conversation_history.append({"role": "user", "content": user_message})

        initial_state: DynamicGraphState = {
            "user_message": user_message,
            "conversation_history": self.conversation_history,
            "intent": None,
            "생애주기": None,
            "신뢰도": 0.0,
            "current_agent": self.current_agent,
            "collected_info": self.collected_info,
            "info_complete": self.info_complete,
            "bot_message": "",
            "quick_replies": [],
            "retrieved_documents": [],
            "final_recommendation": None
        }

        result = self.graph.invoke(initial_state)

        # 상태 업데이트
        self.current_agent = result.get("current_agent")
        self.collected_info = result.get("collected_info", {})
        self.info_complete = result.get("info_complete", False)
        self.conversation_history.append({"role": "assistant", "content": result["bot_message"]})

        return {
            "message": result["bot_message"],
            "quick_replies": result["quick_replies"],
            "생애주기": self.current_agent,
            "info_complete": self.info_complete,
            "collected_info": self.collected_info,
        }

    def reset(self):
        self.conversation_history = []
        self.current_agent = None
        self.collected_info = {}
        self.info_complete = False
