# 6교시 선택 · 12/28 표 모델 연결  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 먼저 6교시까지의 과제를 저장하세요. 6교시 수정 파일은 ai_core.py입니다.
# 아래 ①과 ② 중 하나만 선택하세요. --save는 검증을 통과한 표 모델 설정을 day06.local.env에 기록합니다.
# ① 동봉한 기본 모델을 연결할 때
# python connect_project.py --bundled --save
# ② 개인 모델을 연결할 때 · 따옴표 안을 본인의 실제 인계 폴더 경로로 바꾸세요.
# python connect_project.py "C:/day06/outputs/dry_bean/run01" --save
# 선택한 명령이 성공하면 차례로 확인하세요. 실행 중이던 서버는 다시 시작합니다.
# python assets.py
# python ai_core.py
# python test_work.py 6

"""6교시 · python connect_project.py --bundled --save 또는 개인 인계 폴더를 지정하세요."""
from connections import main


if __name__ == "__main__":
    main("table")
