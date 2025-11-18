"""
RAG 시스템 독립 테스트 스크립트

RAG 검색과 추천 생성을 독립적으로 테스트하고 수정할 수 있습니다.

사용 방법:
    python test_rag.py

참고:
    - 실제 서비스: services/rag.py (기존 코드 그대로)
    - 실험용 프롬프트: rag_prompts.py에서 수정 가능
    - 실험용 RAG: 필요시 rag_prompts.py의 프롬프트를 services/rag.py에 복사
"""
import sys
from services.rag import RAGService


def test_rag_search():
    """RAG 검색만 테스트 (LLM 추천 생성 없이)"""
    print("="*70)
    print("[RAG 검색 테스트]")
    print("="*70)

    rag = RAGService()

    if rag.retriever is None:
        print("❌ ChromaDB 로드 실패")
        return

    # 테스트 쿼리 목록
    test_queries = [
        "대학생 여행 적금 예금",
        "사회초년생 전월세 월 50만원 2년 적금",
        "직장인 주택마련 월 100만원 5년 예금",
        "군인 복학준비 적금",
        "은퇴자 여행 적금"
    ]

    for query in test_queries:
        print(f"\n{'='*70}")
        print(f"[쿼리] {query}")
        print('='*70)

        try:
            docs = rag.retriever.get_relevant_documents(query)
            print(f"✅ 검색 결과: {len(docs)}개 상품\n")

            # 상위 3개 상품 출력
            for i, doc in enumerate(docs[:3], 1):
                product_name = doc.metadata.get("product_name", "Unknown")
                bank = doc.metadata.get("bank", "Unknown")
                print(f"{i}. [{bank}] {product_name}")
                print(f"   내용: {doc.page_content[:200]}...")
                print()

        except Exception as e:
            print(f"❌ 검색 오류: {e}\n")


def test_rag_recommendation():
    """RAG 전체 테스트 (검색 + LLM 추천 생성)"""
    print("\n" + "="*70)
    print("[RAG 추천 생성 테스트]")
    print("="*70)

    rag = RAGService()

    if rag.retriever is None:
        print("❌ ChromaDB 로드 실패")
        return

    # 테스트 시나리오
    test_cases = [
        {
            "생애주기": "대학생",
            "collected_info": {
                "생애주기": "대학생",
                "목표": "여행",
                "월저축": "50만원",
                "기간": "1년"
            }
        },
        {
            "생애주기": "사회초년생",
            "collected_info": {
                "생애주기": "사회초년생",
                "목표": "전월세",
                "목표금액": "2000만원",
                "기간": "2년",
                "월저축": "84만원"
            }
        },
        {
            "생애주기": "직장인",
            "collected_info": {
                "생애주기": "직장인",
                "목표": "주택구입",
                "월저축": "100만원",
                "기간": "5년"
            }
        }
    ]

    for idx, case in enumerate(test_cases, 1):
        print(f"\n{'='*70}")
        print(f"[테스트 케이스 {idx}]")
        print(f"생애주기: {case['생애주기']}")
        print(f"수집정보: {case['collected_info']}")
        print('='*70)

        try:
            recommendation = rag.generate_recommendation(
                case["생애주기"],
                case["collected_info"]
            )

            print(f"\n✅ 추천 결과:\n")
            print(recommendation)
            print()

        except Exception as e:
            print(f"❌ 추천 생성 오류: {e}\n")


def interactive_test():
    """대화형 테스트 모드"""
    print("\n" + "="*70)
    print("[대화형 RAG 테스트]")
    print("="*70)
    print("생애주기와 정보를 입력하여 RAG 추천을 테스트합니다.")
    print("종료하려면 'quit' 입력")
    print("="*70)

    rag = RAGService()

    if rag.retriever is None:
        print("❌ ChromaDB 로드 실패")
        return

    while True:
        print("\n[입력 예시]")
        print("생애주기: 대학생")
        print("목표: 여행")
        print("월저축: 50만원")
        print("기간: 1년")
        print()

        생애주기 = input("생애주기 (대학생/사회초년생/직장인/군인/은퇴자): ").strip()
        if 생애주기.lower() == 'quit':
            break

        목표 = input("목표 (여행/전월세/주택 등): ").strip()
        월저축 = input("월저축 (예: 50만원): ").strip()
        기간 = input("기간 (예: 1년): ").strip()

        collected_info = {
            "생애주기": 생애주기,
            "목표": 목표,
            "월저축": 월저축,
            "기간": 기간
        }

        print("\n" + "="*70)
        try:
            recommendation = rag.generate_recommendation(생애주기, collected_info)
            print(f"\n✅ 추천 결과:\n")
            print(recommendation)
        except Exception as e:
            print(f"❌ 오류: {e}")
        print("="*70)


def main():
    """메인 함수"""
    print("""
╔═══════════════════════════════════════════════════════════════════╗
║                   RAG 시스템 독립 테스트                           ║
╚═══════════════════════════════════════════════════════════════════╝

💡 참고:
   - 기존 RAG 코드는 그대로 유지됩니다
   - rag_prompts.py에서 다양한 프롬프트 실험 가능
   - 마음에 드는 프롬프트는 services/rag.py에 복사해서 사용하세요

테스트 모드를 선택하세요:
1. RAG 검색 테스트 (LLM 없이 검색만)
2. RAG 추천 생성 테스트 (검색 + LLM 추천)
3. 대화형 테스트 (직접 입력)
4. 전체 테스트 (1+2)
""")

    choice = input("선택 (1/2/3/4): ").strip()

    if choice == "1":
        test_rag_search()
    elif choice == "2":
        test_rag_recommendation()
    elif choice == "3":
        interactive_test()
    elif choice == "4":
        test_rag_search()
        input("\n[Enter를 눌러 계속...]")
        test_rag_recommendation()
    else:
        print("❌ 잘못된 선택입니다.")
        return


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n프로그램을 종료합니다.")
        sys.exit(0)
