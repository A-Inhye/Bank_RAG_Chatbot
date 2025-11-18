import json
from typing import List, Any, Dict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.output_parsers import StrOutputParser
import config


class RAGService:
    def __init__(self):
        self.retriever = self._initialize_retriever()
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.3)
        self.prompt = ChatPromptTemplate.from_template(
            """금융 상담 전문가. 사용자 프로필과 검색 상품으로 추천.

__프로필:__ {생애주기}, {collected_info}
__상품:__ {context}

__추천 형식:__
{생애주기}분께 딱 맞는 상품!

1. __[상품명]__ ([은행])
   - 특징
   - 추천 이유

2. __[상품명]__ ([은행])
   ...

3. __[상품명]__ ([은행])
   ...
"""
        )

    def _initialize_retriever(self):
        print(" ChromaDB 로딩 중...")
        try:
            embeddings = HuggingFaceEmbeddings(
                model_name=config.EMB_MODEL_NAME,
                model_kwargs=config.EMB_MODEL_KWARGS,
                encode_kwargs=config.EMB_ENCODE_KWARGS,
            )

            vectorstore = Chroma(
                persist_directory=config.PERSIST_DIRECTORY,
                collection_name=config.COLLECTION_NAME,
                embedding_function=embeddings,
            )

            retriever = vectorstore.as_retriever(
                search_type="similarity",
                search_kwargs={"k": config.SEARCH_K}
            )
            print("ChromaDB 로드 완료")
            return retriever

        except Exception as e:
            print(f"ChromaDB 로드 실패: {e}")
            print("RAG 기능 없이 실행됩니다")
            return None

    def _format_docs(self, docs: List[Any]) -> str:
        formatted = []
        for i, doc in enumerate(docs, 1):
            product_name = doc.metadata.get("product_name", "Unknown")
            content = doc.page_content[:400]
            formatted.append(f"[{i}] {product_name}\n{content}")
        return "\n---\n".join(formatted)

    def generate_recommendation(self, 생애주기: str, collected_info: Dict) -> str:
        if self.retriever is None:
            return "죄송합니다. 현재 상품 추천 시스템을 사용할 수 없습니다."

        # 검색 쿼리 생성
        query_parts = [생애주기]

        if "목표" in collected_info and collected_info["목표"] != "일반저축":
            query_parts.append(collected_info["목표"])
        if "월저축" in collected_info:
            query_parts.append(f"월 {collected_info['월저축']}")
        if "기간" in collected_info:
            query_parts.append(collected_info["기간"])

        query_parts.append("적금 예금")
        query = " ".join(query_parts)

        print(f"\n[RAG 검색] {query}")

        # 문서 검색
        docs = self.retriever.get_relevant_documents(query)
        print(f"[결과] {len(docs)}개 상품")

        for i, doc in enumerate(docs[:3], 1):
            print(f"  {i}. {doc.metadata.get('product_name', 'Unknown')}")

        # LLM 기반 추천 생성
        chain = (
            {
                "생애주기": lambda _: 생애주기,
                "collected_info": lambda _: json.dumps(collected_info, ensure_ascii=False),
                "context": lambda _: self._format_docs(docs[:3]),
            }
            | self.prompt
            | self.llm
            | StrOutputParser()
        )

        return chain.invoke({})
