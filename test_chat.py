import requests
import json

BASE_URL = "http://localhost:8000"
SESSION_ID = "terminal_test"


def print_separator():
    print("\n" + "="*70)


def chat(message: str):
    """메시지 전송"""
    try:
        response = requests.post(
            f"{BASE_URL}/chat",
            json={
                "user_message": message,
                "session_id": SESSION_ID
            },
            timeout=30
        )

        if response.status_code == 200:
            data = response.json()

            print_separator()
            print(" 금톡이:")
            print(data["message"])

            if data.get("quick_replies"):
                print("\n 빠른 답변:")
                for i, reply in enumerate(data["quick_replies"], 1):
                    print(f"  {i}. {reply}")

            if data.get("생애주기"):
                print(f"\n 생애주기: {data['생애주기']}")

            if data.get("collected_info"):
                print(f" 수집된 정보: {json.dumps(data['collected_info'], ensure_ascii=False)}")

            print_separator()

        else:
            print(f" 오류: {response.status_code}")
            print(response.text)

    except requests.exceptions.ConnectionError:
        print(" 서버에 연결할 수 없습니다.")
        print(" 먼저 서버를 실행하세요: python main.py")
    except Exception as e:
        print(f" 오류 발생: {e}")


def reset_session():
    try:
        response = requests.post(
            f"{BASE_URL}/reset",
            json={"session_id": SESSION_ID}
        )
        if response.status_code == 200:
            print(" 세션이 초기화되었습니다.")
        else:
            print(f" 초기화 실패: {response.status_code}")
    except Exception as e:
        print(f" 오류 발생: {e}")


def check_server():
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            return True
        return False
    except:
        return False


def main():
    print(" 금융톡톡 터미널 테스트")
    print("명령어: /reset (초기화), /quit (종료)")

    if not check_server():
        print("서버가 실행되지 않았습니다!")
        print("다른 터미널에서 먼저 서버를 실행하세요:")
        print("   python main.py")
        print()
        return

    print(" 서버 연결 확인\n")

    while True:
        try:
            user_input = input(" 나: ").strip()

            if not user_input:
                continue

            if user_input == "/quit":
                print("\n 종료합니다.")
                break

            elif user_input == "/reset":
                reset_session()
                continue

            chat(user_input)

        except KeyboardInterrupt:
            print("\n\n 종료합니다.")
            break
        except Exception as e:
            print(f" 오류: {e}")


if __name__ == "__main__":
    main()
