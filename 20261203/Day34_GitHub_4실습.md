# DAY 34 · GitHub 팀 협업 공통 실습

**2026.12.03(목) | 3교시 설명 직후 | 전원 공통**  
**환경:** Windows 11 · VS Code · Git Bash · GitHub 계정

> 이번 실습에서 만드는 Repository는 실제 1차 팀 프로젝트에서 계속 사용합니다. 프로젝트 폴더 구조와 기술 스택은 팀에서 자율적으로 결정합니다. 오늘은 협업이 가능한 저장소와 최소 세 파일만 준비합니다. 별도의 난이도 구분은 없습니다. 이미 협업 github Repository를 구축하신 팀은 프로젝트에 대한 프로젝트개요, 팀원, 폴더구조, 아키텍처, 기술스택 등에 대한 README.md를 작성합니다. (지금 작성하는 내용은 추후에 변경해도 괜찮습니다. 아직은 내용보다 협업 도구를 사용해보는데 집중합니다.)

## 1. 실습 목표 및 최종 결과

- 팀 대표가 저장소를 만들고 팀원을 초대한다.
- 모든 팀원이 Clone → 파일 수정 → Add → Commit → Push → Pull Request(PR) → 동료 Review/Merge → Pull 과정을 직접 수행한다.
- 팀의 소개와 Commit Convention, 협업 규칙을 합의하여 문서화한다.

```text
<팀이 정한 Repository 이름>/
├── README.md          # 프로젝트 및 팀 소개
├── CONTRIBUTING.md    # Commit Convention 및 협업 규칙
└── .gitignore         # Git으로 관리하지 않을 파일
```

`app/`, `docs/`, `tests/` 등은 오늘 만들지 않아도 됩니다. 실제 개발을 시작할 때 팀이 자유롭게 구성합니다. 주제·역할 미확정 시 `TBD`(추후 결정)라고 기록합니다. 팀명과 GitHub ID 이외에 개인정보를 공개하지 않습니다.

## 2. 시간 및 역할

| 팀 대표 A | 팀원 B·C·D / 공통 업무 |
|---|---|
| Private Repository 생성·초대 | 각자 GitHub 로그인·초대 수락·Git Bash 확인 |
| 초기 세 파일 작성, dev 생성 및 Push | Clone, dev 체크아웃, 각자의 Branch 준비 |
| A: README 프로젝트 소개 작성 | B: README 팀 소개 / C: CONTRIBUTING 규칙 / D: .gitignore 작성 |
| 각자의 PR 생성 및 교차 리뷰 | 전원 Commit·Push·PR·Review, 승인된 PR 순차 Merge |
| dev 검증 후 dev → main PR 및 Merge | 전원 Pull, 파일·이력 확인 |

사전에 GitHub 로그인과 Git 설치가 완료되었다는 기준의 권장 시간입니다. 인증·권한 문제 발생 시 강사에게 도움을 요청하고, 정상 동작을 확인할 때까지 진행하세요. 시간 때문에 리뷰를 생략하거나 강제 Push하지 않습니다.

## 3. Repository 생성 및 팀원 초대 (팀 대표)

1. [GitHub](https://github.com/) 로그인 → 우측 상단 `+` → **New repository** (또는 [직접 생성](https://github.com/new)).
2. Owner는 팀 대표 계정(또는 팀이 이미 보유한 Organization) 선택. Repository name은 팀명으로 자유롭게 정한다. 예: `team-01-ai-agent`.
3. Visibility: **Private 권장**. `Add README`를 활성화한다. Git ignore: None(직접 작성할 예정), License: None. `Create repository` 클릭.
4. 개인 소유 Repository: **Settings → Collaborators** (Access 영역) → **Add people** → 팀원 GitHub ID 검색 → 초대. Organization 소유의 경우 Collaborators and teams 등 메뉴 및 권한을 확인하여 팀원에게 Write 권한을 부여한다.
5. 팀원은 이메일 또는 GitHub 알림에서 초대를 수락하고 저장소 URL로 들어간다. 페이지가 열리고 Code 버튼을 확인할 수 있어야 한다. 팀 대표는 접근 권한을 확인한다.

> 개인 소유 저장소의 Collaborator 권한은 Organization의 세부 역할 설정과 다릅니다. 개인 Free/Private 저장소에서는 보호 규칙 등 일부 기능이 제한될 수 있으므로 강제 설정하지 않고 팀 규칙으로 직접 Push를 금지합니다.

## 4. Clone 및 dev 초기화

### 4-1. 전원: Git 확인

VS Code의 Terminal → New Terminal → Git Bash를 선택하거나 Git Bash를 직접 연다.

```bash
git --version
git config --get user.name
git config --get user.email
```

미설정일 경우 아래 예시의 값을 자신의 정보로 바꿔 설정한다. 공개 이메일 대신 GitHub의 noreply 주소 사용 가능. 다른 사람의 계정·토큰은 사용하지 않는다.

```bash
git config --global user.name "내 GitHub 이름"
git config --global user.email "내 GitHub 계정 이메일 또는 noreply 주소"
```

### 4-2. 전원: Clone

GitHub Repository의 `Code` → `HTTPS` → URL 복사. 아래 `OWNER`, `REPO`를 실제 값으로 바꾼다. 예시는 Git Bash 기준이다.

```bash
cd /c/workspace  # 해당 폴더가 없으면 먼저 mkdir -p /c/workspace
# 실제 URL을 붙여 넣는다.
git clone PM의_git_레파지토리_주소
cd REPO
git remote -v
git status
code .
```

`code .` 명령이 없다면 VS Code → File → Open Folder로 Clone한 폴더를 연다. HTTPS 인증 창이 나오면 Git Credential Manager를 통한 자신의 GitHub 로그인으로 인증한다. GitHub 계정 비밀번호를 Git 명령의 인증 비밀번호로 입력하는 방식은 지원되지 않는다. 토큰을 파일·명령 URL·채팅에 남기지 않는다.

### 4-3. A만: dev와 최소 파일의 초기 기준점 만들기

main에 README가 이미 있는 상태에서 진행한다. 초기 기준점 설정에 한하여 팀 대표가 dev를 직접 Push한다.

```bash
git switch main
git pull --ff-only origin main
git switch -c dev
```

VS Code에서 `README.md`를 다음 골격으로 교체한다. 팀원 B가 작성할 영역과 A가 작성할 영역 사이의 제목·구분선을 유지하면 충돌을 줄일 수 있다.

```markdown
# 팀 프로젝트

## 프로젝트 소개
- 프로젝트명: TBD
- 해결할 문제: TBD
- 주요 사용자: TBD

---

## 팀 소개
- A: TBD
- B: TBD
- C: TBD
- D: TBD
```

`CONTRIBUTING.md`를 만든다.

```markdown
# 협업 규칙

## Commit Convention
- TODO: 팀이 정한 형식과 유형 작성

## Branch / Pull Request / Review
- TODO: 팀이 합의한 규칙 작성
```

`.gitignore`를 만든다. 처음에는 다음 한 줄만 넣고 D가 실습 중 보강한다.

```gitignore
.env
```

```bash
git add README.md CONTRIBUTING.md .gitignore
git diff --cached
git commit -m "chore: initialize team collaboration files"
git push -u origin dev
```

GitHub 브랜치 목록에 dev가 생겼고 dev에 세 파일이 보이는지 확인하여 팀원에게 알려 준다.

### 4-4. B·C·D: dev로 이동 / A: dev 최신 상태 확인

B·C·D는 dev가 생성된 뒤 아래를 실행한다. 이미 로컬 dev가 있다면 `git switch dev`를 사용한다.

```bash
git fetch origin
git switch --track origin/dev
git pull --ff-only origin dev
git status
```

A는 `git switch dev` → `git pull --ff-only origin dev`로 확인한다. 이후 모든 팀원은 main/dev에서 직접 수정하지 않고 자신의 작업 Branch를 사용한다.

## 5. 팀원별 수정 및 Commit / Push (전원)

각자 자기 역할에 해당하는 한 Branch만 만든다. 이름은 예시이며 역할은 실제 팀 직무 확정이 아니다.

| 팀원 | Branch | 수정할 파일·범위 | Commit 메시지 예시 |
|---|---|---|---|
| A | `feat/team-intro` | README의 프로젝트 소개만 | `docs: describe project goal` |
| B | `feat/member-intro` | README의 팀 소개만 | `docs: introduce team members` |
| C | `feat/convention` | CONTRIBUTING의 전체 규칙 | `docs: define commit convention` |
| D | `feat/gitignore` | .gitignore 보강 | `chore: add git ignore rules` |

### 5-1. Branch 생성

자기 Branch명으로 바꿔 실행한다. 다음은 A 예시.

```bash
git status
git switch dev
git pull --ff-only origin dev
git switch -c feat/team-intro
```

### 5-2. 파일 작성 기준

- A: 프로젝트명·사용자·해결할 문제를 1~3문장으로 작성. 아직 주제를 확정하지 않았다면 `후보 논의 중`이라고 작성해도 된다.
- B: 팀명·팀원 표시명 또는 GitHub ID·관심 분야를 작성. 최종 역할을 정할 필요는 없다. A의 프로젝트 소개 영역은 수정하지 않는다.
- C: 아래 Commit Convention과 팀 협업 규칙을 논의하여 `CONTRIBUTING.md`에 작성. 팀 합의에 따라 문구·형식 수정 가능.
- D: `.gitignore`를 아래 예시를 참고하여 보강. 실제 비밀 파일이 아니라 파일명 패턴만 작성한다.

#### CONTRIBUTING.md 작성 예시 (C)

```markdown
# 협업 규칙

## Commit Convention
형식: type: 변경 내용을 짧고 구체적으로 작성

| type | 의미 |
|---|---|
| feat | 새로운 기능 추가 |
| fix | 결함 수정 |
| docs | 문서 작성 및 수정 |
| refactor | 동작 변경 없이 코드 구조 개선 |
| test | 테스트 추가·수정 |
| chore | 설정·환경·기타 유지보수 |
| style | 의미 변경 없는 코드 형식 수정 |

예시:
- feat: add report search tool
- fix: handle empty retrieval result
- docs: update README
- test: add missing report case
- feat: AGENT-12 add retrieval tool (Jira 업무 Key가 있을 때 예시)

## Branch / Pull Request / Review
- main: 검증된 결과를 관리한다.
- dev: 개발 통합 기준점이다.
- feat/* 또는 fix/*: 개인 작업 Branch이다.
- 작업 전 dev 최신화, 작은 단위 Commit, PR의 base=dev/compare=작업 Branch 확인.
- 작성자 외 다른 팀원이 Files changed와 검증 결과를 확인한다.
- 리뷰를 반영하고 승인된 PR만 순차적으로 Merge한다.
- 병합 후 모든 팀원은 dev에서 Pull하여 동기화한다.
- 충돌은 양쪽 변경의 의도를 확인한 뒤 합의하여 해결한다.
- API Key, .env, 개인정보, 회사 기밀 데이터 및 대용량 모델 파일은 올리지 않는다.
```

#### .gitignore 작성 예시 (D)

```gitignore
# Python 가상환경 및 캐시
.venv/
venv/
__pycache__/
*.py[cod]
.pytest_cache/

# 환경 변수와 비밀
.env
.env.*
!.env.example

# 실습 결과 및 로컬 로그
outputs/
*.log
```

`.gitignore`는 아직 추적하지 않는 파일의 추가를 방지한다. 이미 Commit한 파일이나 노출된 비밀정보를 지워 주지는 않는다. 실제 비밀이 Push되면 즉시 해당 키를 폐기/재발급하고 팀 및 강사와 후속 조치를 진행한다. 데이터·모델·IDE 설정의 제외 정책은 팀이 추가로 정한다.

### 5-3. Commit 및 Push

파일을 저장한 뒤 아래를 실행한다. A 예시이며 B/C/D는 파일명·메시지·Branch를 자기 값으로 바꾼다. 여러 파일을 무조건 `git add .` 하지 않는다.

```bash
git status
git diff
git add README.md
git diff --cached
git commit -m "docs: describe project goal"
git push -u origin feat/team-intro
```

정상 확인: GitHub `Code` → Branch 목록에서 자신의 Branch를 선택하면 수정 내용이 보인다. `git status`에서 working tree clean을 확인한다.

## 6. Pull Request 생성 · 검토 · 병합

### 6-1. 전원: PR 생성

1. Repository → **Pull requests → New pull request** 또는 Push 후 표시된 `Compare & pull request`.
2. **base = dev** (변경을 받을 곳), **compare = 자신의 feat/...** (변경을 보낼 곳).
3. `Files changed`에 담당 변경만 있는지 확인한다. 제목과 설명 작성 → `Create pull request`.
4. PR 설명 예시: 무엇을 바꿨는지 / 왜 바꿨는지 / 확인한 내용(파일 표시, 오탈자, 비밀정보 없음).

### 6-2. 전원: 다른 팀원의 PR 검토 및 병합

| Reviewer | 검토할 PR |
|---|---|
| A | B의 팀 소개 |
| B | C의 협업 규칙 |
| C | D의 .gitignore |
| D | A의 프로젝트 소개 |

`Files changed`에서 변경을 읽고 `Review changes` → Approve 또는 Comment / Request changes. 권한상 정식 Approve가 불가능하면 검토 내용을 댓글로 남긴다. 본인 PR을 본인이 승인하지 않는다. 수정 의견이 있다면 작성자가 같은 Branch에 수정 후 Commit·Push하면 기존 PR에 반영된다.

팀은 PR을 **한 건씩** 확인하고 Merge한다. Reviewer가 병합 권한을 가진 경우 담당 PR을 직접 Merge하고, 권한/규칙상 불가능하면 팀 대표가 리뷰 확인 후 Merge한다. 기본 예시는 `Merge pull request → Confirm merge`이다. Merge 방식은 팀에서 합의한다. 모두 Merge되기 전에는 dev를 main에 병합하지 않는다.

### 6-3. 충돌 발생 시 (실제로 발생한 경우에만)

README의 같은 부분을 수정했거나 dev에 먼저 합쳐진 변경과 충돌할 수 있다. 해당 PR 작성자가 자기 Branch에서 실행한다.

```bash
git status
# 자기 feat Branch에 있는지 확인 후, 작업 중인 수정은 먼저 저장/Commit한다.
git fetch origin
git merge origin/dev
# 충돌 시 VS Code에서 충돌 파일을 열어 양쪽 내용을 검토한다.
# <<<<<<<, =======, >>>>>>> 마커를 제거하고 팀 합의 내용으로 수정한다.
git status
git add README.md  # 실제 충돌 해결 파일명으로 바꾼다.
git diff --cached
git commit -m "docs: resolve team document conflict"
git push
```

자동 병합에 성공했다면 별도의 충돌 해결 Commit은 필요하지 않다. 중단하고 병합 전으로 돌아가려면 깨끗한 상태에서 시작했을 때 `git merge --abort`를 사용한다. `git push --force`, `git reset --hard`로 팀원의 변경을 제거하지 않는다. 리뷰를 다시 받은 뒤 Merge한다.

## 7. Pull 및 최종 검증

모든 팀원이 자신의 작업을 Commit한 상태에서 진행한다.

```bash
git switch dev
git pull --ff-only origin dev
git status
git ls-files
git log --oneline --graph --all -15
```

세 파일만 추적되고 있는지, 두 Markdown 문서에 팀의 소개 및 규칙이 합쳐졌는지 확인한다. `.gitignore`가 실제로 매칭되는지 파일을 만들지 않고 확인할 수 있다.

```bash
git check-ignore -v .env .venv/test __pycache__/test.pyc outputs/result.txt
```

팀 대표는 GitHub에서 **base=main / compare=dev** PR을 열고, 다른 팀원이 검토한 후 Merge한다. 이 PR은 초기 협업 문서를 실제 기본 Branch에 반영하기 위한 것이다. 모두 `main`의 세 파일을 확인하고 자신의 작업을 동기화한다.

```bash
git switch main
git pull --ff-only origin main
git ls-files
git switch dev
git pull --ff-only origin dev
```

## 8. 완료 확인 (별도 파일 제출 요구 없음)

- [ ] 팀원 전원이 Repository에 접근하고 Clone했다.
- [ ] main / dev 및 각자 작업 Branch를 사용했다.
- [ ] 모든 팀원이 파일 수정, Commit, Push, PR 및 동료 Review를 경험했다.
- [ ] PR을 검토한 뒤 병합했고, 모든 팀원이 Pull하여 최신 변경을 확인했다.
- [ ] README.md / CONTRIBUTING.md / .gitignore 세 파일이 main과 dev에 있으며 내용이 합의되었다.
- [ ] 비밀정보, 불필요한 파일, 강제 Push가 없었다.

## 9. 자주 발생하는 문제

| 상황 | 해결 방법 |
|---|---|
| `Repository not found` / 403 | URL, 로그인 계정, 초대 수락, 쓰기 권한 확인. Private 저장소는 초대가 필요하다. |
| `Authentication failed` | Git Credential Manager의 브라우저 로그인 또는 조직이 승인한 인증 사용. 다른 계정의 캐시 여부 확인. |
| `invalid reference: dev` | 대표가 dev Push했는지 확인 후 `git fetch origin`; `git switch --track origin/dev` 실행. |
| `a branch named ... already exists` | 기존 작업이 있는지 `git branch`/`git status` 확인 후 `git switch 브랜치명`. |
| `non-fast-forward` / `--ff-only` 실패 | 강제 Push하지 말고 현재 Branch, 원격 이력, 미커밋 변경을 확인하여 팀과 병합 방법을 합의한다. |
| PR에 변경이 없거나 너무 많음 | base/compare가 반대이거나 Branch 기준점이 잘못되었는지 확인. Files changed를 반드시 검토한다. |
| `Merge conflicts` | 6-3 절차. 충돌 해결 후 테스트 및 재검토. |
| 팀원 PR이 Merge 불가 | 리뷰 요구·보호 규칙·권한·충돌 확인. 강제로 우회하지 않는다. |
| `CONTRIBUTING.md.txt`처럼 잘못 저장 | VS Code Explorer에서 정확한 파일명 확인. `.gitignore` 앞에 점이 있는지 확인. |

## 10. 공식 참고자료

- [GitHub Repository 생성](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository)
- [개인 Repository에 Collaborator 초대](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository)
- [Clone](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository)
- [Pull Request 생성](https://docs.github.com/en/pull-requests/how-tos/create-pull-requests/creating-a-pull-request)
- [PR 검토](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request)
- [Git merge](https://git-scm.com/docs/git-merge)

---
한로 강민준 · 생성형 AI·LLM 및 RAG 엔지니어링 · DAY 34
