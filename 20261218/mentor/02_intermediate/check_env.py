"""Git Bash에서 python check_env.py로 실행하세요. API 호출이나 값 출력은 없습니다."""
import argparse
from common.api_settings import ENV_FILE, KEYS, email_ok, setting


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init", action="store_true", help="현재 난이도에 .env가 없을 때만 빈 양식을 복사합니다.")
    args = parser.parse_args()
    if args.init:
        # 파일을 만들기 전에 양식을 읽습니다. xb는 기존 파일이 있으면 덮어쓰지 않습니다.
        try:
            template = ENV_FILE.with_name(".env.example").read_bytes()
            with ENV_FILE.open("xb") as output:
                output.write(template)
            print(".env를 만들었습니다. 선택한 서비스의 값만 입력한 뒤 저장하세요.")
        except FileExistsError:
            print("기존 .env를 그대로 유지했습니다.")
        except OSError:
            parser.error("이 폴더의 .env.example과 쓰기 권한을 확인하세요.")
    print("필수 실습 · 지진과 날씨에는 네 설정값이 필요 없습니다.")
    print("현재 난이도 .env ·", "파일 있음" if ENV_FILE.is_file() else "파일 없음")
    print("선택 실습 · 로컬 설정 상태만 확인합니다. 발급값의 유효성은 확인하지 않습니다.")
    ready = {}
    for key in KEYS:
        try:
            value = setting(key)
            status = "입력됨" if value else "비어 있음"
            if value and key == "SEC_CONTACT_EMAIL" and not email_ok(value):
                status = "이메일 형식 확인"
        except ValueError:
            status = "파일 인코딩 또는 입력 형식 확인"
        print(f"{key} · {status}")
        ready[key] = status == "입력됨"
    if ready["NAVER_CLIENT_ID"] != ready["NAVER_CLIENT_SECRET"]:
        print("NAVER 지역 검색에는 같은 앱의 ID와 Secret이 모두 필요합니다.")
    print("선택 실습을 하려면 03_api_collection/README.md의 발급 절차를 확인하세요.")


if __name__ == "__main__":
    main()
