# DAY 34 · Jira Cloud 팀 협업 공통 실습안내서

**2026.12.03(목) · 6교시 · 팀 공통 실습 · 목표 25분**  
**환경:** Windows 11, 웹 브라우저, 팀원 4명 / 난이도 구분 없음

## 0. 실습 목적과 준비

오늘은 Jira Cloud에 처음 가입하고 팀이 함께 사용할 프로젝트 관리 공간을 만든다. Epic 단위로 업무를 분해하고, Story/Task를 등록하여 실제 팀원이 담당자와 진행 상태를 공유할 수 있도록 한다. GitHub에 만든 팀 Repository와는 별개로 Jira는 **업무·일정·검증 증거**를 관리한다.

- 팀 대표 1명만 Jira 사이트와 프로젝트 공간을 생성한다. 나머지 팀원은 자신의 Atlassian 계정으로 초대를 수락한다. 네 사람이 각각 별도 사이트를 만들지 않는다.
- Jira Free는 사이트당 최대 10명 사용자 범위의 무료 플랜이다(2026.12.02 공식 안내 확인). 4인 팀은 팀별 사이트를 사용한다. 유료 평가판, 결제 정보 입력, 불필요한 앱 추가는 선택하지 않는다. 실제 플랜 상태는 가입 후 확인한다.
- 각자 사용할 이메일 주소와 팀 GitHub Repository 주소를 준비한다. 실제 고객 데이터, 비밀번호, API Key는 입력하지 않는다.
- 최신 Jira Cloud에서는 Project/Issue 대신 Space/Work item이라는 용어를 사용하는 화면이 있다. 한국어 UI에서는 공간/프로젝트, 업무/이슈 등으로 표시될 수 있다. 메뉴 배치는 계정, 언어, 권한, 배포 시점에 따라 다르다.
- 프로젝트 주제가 아직 확정되지 않았다면 아래 보고서 분석 Agent의 **연습용 업무**를 사용한다. 내일 실제 주제에 맞추어 수정한다. 예시 ID는 설명용이며 실제 Key는 Jira가 자동으로 부여한다.

| 팀 대표 | 팀원 전체 |
|---|---|---|
| 무료 사이트 개설, 가입 확인 | 각자 계정 준비 및 인증 |
| Scrum 공간 생성, 3명 초대 | 초대 수락, 같은 공간 접속 |
| Epic 생성 분담 및 계층 확인 | 각자 Epic 한 건 또는 담당 업무 생성 |
| 등록 결과 검토 | 각자 Story/Task 2개 등록, Parent·담당자 확인 |
| Backlog·Sprint 확인 | 상태 변경, GitHub 링크 및 최종 확인 |

> 25분은 계정 인증과 초대가 원활할 때의 목표 시간이다. 인증 지연 시 Epic과 하위 업무 등록을 우선한다. 이 실습은 최종 50분 킥오프 미팅과 별개다.

## 1. Atlassian 계정 가입 및 Jira 사이트 만들기

### 1-1. 팀 대표 — 무료 Jira 시작

1. Chrome 또는 Edge를 열고 [Jira Free 공식 가입 페이지](https://www.atlassian.com/try/cloud/signup?bundle=jira-softwareedition%3Dfree)에 접속한다.
2. Work email에 사용할 이메일을 입력하고 **Sign up**을 선택한다. 이미 계정이 있다면 Log in으로 로그인한다. Google 등 제공되는 로그인 방법도 사용할 수 있다.
3. 이메일 확인이나 비밀번호 설정이 나오면 안내에 따라 본인 계정 인증을 완료한다. 다른 팀원의 인증 코드를 대신 받지 않는다.
4. 새 사이트 주소를 지정하는 화면이 나오면 팀에서 정한 이름을 사용한다. 예: `ai-camp-team03` → `ai-camp-team03.atlassian.net` (예시이며 실제 사용 가능한 이름을 선택한다).
5. 제품 선택 화면에서는 **Jira**를 선택한다. Jira Service Management(고객지원용)나 다른 제품을 추가할 필요는 없다.
6. Free 플랜인지 확인한다. 가입 과정에서 별도 체험판이 선택되었다면 관리자 화면의 Billing/Subscriptions에서 플랜을 확인하고 불필요한 결제 설정은 진행하지 않는다.
7. 사이트 개설이 끝나면 브라우저 주소를 팀원에게 공유한다. 시작 마법사에서 팀과 업무를 묻는 경우 아래 Scrum 공간 생성 단계와 중복되지 않게 진행한다.

**확인:** 대표가 자신의 `*.atlassian.net` 사이트에서 Jira의 사이드바와 Create 버튼을 볼 수 있다.

### 1-2. 나머지 팀원 — 본인 계정 준비

- 기존 Atlassian 계정이 있으면 해당 이메일 주소를 대표에게 알려준다.
- 없다면 [Atlassian 계정 가입](https://id.atlassian.com/signup)에서 계정을 만들거나 대표의 초대 이메일을 통해 가입한다. 가입 페이지에서 별도 Jira 사이트를 만들도록 유도될 경우 사이트 생성은 진행하지 않는다.
- 이메일 인증을 완료한 후 아래 3단계의 초대를 기다린다.

## 2. 팀 대표 — 프로젝트(Space) 만들기

1. Jira 사이드바에서 **Spaces** 옆 `+` 또는 **Create space**를 선택한다. 이전 UI에서는 Projects → Create project로 보일 수 있다.
2. Template library에서 Software development / Scrum 템플릿을 찾아 **Use template**을 선택한다.
3. **Team-managed**를 선택한다. Company-managed는 조직 단위 설정이 많아 이 실습에서는 사용하지 않는다.
4. 다음 예시처럼 이름과 Key를 정한다. Key 수정이 가능한 경우 짧고 식별하기 쉬운 영문 키를 선택한다.

   | 입력 필드 | 예시 |
   |---|---|
   | Space name | Team 03 AI Agent Project |
   | Key | T03 |
   | Template | Scrum |
   | Management | Team-managed |

5. 미리보기 또는 기본 업무 유형 선택 화면이 나오면 Epic, Story, Task, Bug와 Backlog/Sprints 사용 여부를 확인한다. **Create** 또는 **Next**로 생성한다.
6. 사이드바에서 Backlog, Board(또는 Active sprints), Space settings를 확인한다. Backlog가 안 보이면 공간 메뉴의 `+`(Add to navigation) 또는 Space settings → Features에서 활성화한다. Sprints 기능이 꺼져 있으면 Backlog를 활성화한 후 Features → Sprints를 켠다.
7. 자동 생성된 예제 업무는 실습에서 사용하지 않아도 된다. 다른 팀의 업무나 기존 실제 업무를 삭제하지 않는다.

**확인:** 팀 공간이 하나 생성되었고 Space Key와 URL을 확인할 수 있다.

공식 가이드: [Create a new space](https://support.atlassian.com/jira-software-cloud/docs/create-a-new-project/), [Enable agile features](https://support.atlassian.com/jira-software-cloud/docs/enable-agile-features-in-team-managed-projects/).

## 3. 팀원 초대 및 접속 확인

### 3-1. 대표 — Jira 접근 초대

1. Jira의 Settings(톱니바퀴) → User management 또는 [Atlassian Administration](https://admin.atlassian.com/)으로 이동한다.
2. 자신이 만든 조직/사이트를 선택한다. 사용자 관리 화면(Directory → Users 또는 Users)에서 **Invite users**를 선택한다.
3. 팀원 3명의 이메일을 입력한다. Jira 앱 접근 권한을 선택한다. 일반 사용자로 초대하고 필요하지 않은 관리자 권한은 부여하지 않는다.
4. 내용을 확인하고 Invite/Grant access를 선택한다.
5. 팀원의 초대 수락 후 Jira 팀 공간으로 돌아간다. Space 이름 옆 `⋯` → **Space settings → Access**에서 팀원이 참여 가능한지 확인한다. 필요한 경우 Add people로 팀원을 추가한다. Free 플랜이나 공간 설정에 따라 역할/접근 제어 메뉴가 제한될 수 있다. 권한을 무리하게 변경하거나 유료 플랜으로 전환하지 않는다.

### 3-2. 팀원 — 초대 수락

1. Atlassian 초대 메일을 열고 초대 링크를 누른다.
2. 초대받은 이메일로 로그인한다. 이미 다른 계정으로 로그인했다면 올바른 계정으로 전환한다.
3. 팀 대표가 공유한 사이트 URL과 Space URL을 연다.
4. 네 사람이 같은 Space 이름, Key, Backlog를 보는지 확인한다.

**확인:** 4명 모두 같은 프로젝트에 접근하고 자신에게 할당된 업무를 수정할 수 있다. 대표 화면에서만 접근 가능하면 아직 협업 환경이 완성된 것이 아니다.

공식 가이드: [Add people to team-managed spaces](https://support.atlassian.com/jira-software-cloud/docs/add-people-to-team-managed-projects/).

## 4. 업무 유형과 계층 이해

```text
Epic: 큰 업무 범위
├── Story: 사용자에게 제공할 가치
│   └── Subtask: Story의 세부 실행 작업(필요할 때)
├── Task: 구체적인 개발·분석·문서 작업
└── Bug: 발견된 결함과 재현·수정 업무
```

기본 계층에서 Story, Task, Bug는 동일한 수준이다. Story 아래 Task를 억지로 만들지 않는다. 더 작은 실행 단위가 필요하면 Subtask로 분해하거나 관련 Task를 링크한다. Epic은 여러 표준 업무의 Parent가 될 수 있고 각 표준 업무의 Parent는 하나이다.

## 5. Epic 네 개 만들기 — 팀원별 하나씩

### 5-1. 첫 Epic 생성

1. 상단 **Create** 버튼을 선택한다.
2. Space가 우리 팀인지 확인하고 Work type에서 **Epic**을 선택한다.
3. Summary(제목), Description을 작성한다. 필요한 경우 담당자도 지정한다.
4. Create를 눌러 저장하고 자동 부여된 Key를 확인한다.
5. 다른 팀원도 자신의 Epic을 같은 방법으로 생성한다. 중복 생성하지 않도록 먼저 담당을 합의한다.

| 팀원 | Epic 제목 | 설명 예시 |
|---|---|---|
| A · PM/기획 | [PLAN] 프로젝트 기획 및 품질관리 | 사용자 문제, MVP 범위, 요구사항과 완료 기준 정의 |
| B · Data | [DATA] 데이터 수집 및 DB 구축 | 데이터 출처·정제·스키마·조회용 데이터 준비 |
| C · AI | [AI] 검색 및 AI 기능 구현 | Embedding/Retrieval 및 근거 검색, 평가 |
| D · Agent | [APP] Agent 및 Web 서비스 구현 | Tool 호출, API, UI 연결과 오류 처리 |

### 5-2. Backlog의 Epic 패널 확인

Backlog를 열고 Epic 필터의 Epic panel 토글 또는 View settings → Epic panel을 켠다. 생성한 4개 Epic이 표시되는지 확인한다. 이 패널에서 `+ Create Epic`으로 추가할 수도 있다. Epic 유형이 없다면 관리 권한을 가진 대표가 Space settings의 Work types를 확인한다.

공식 가이드: [Manage epics in team-managed spaces](https://support.atlassian.com/jira-software-cloud/docs/manage-epics-in-team-managed-projects/).

## 6. Epic별 Story/Task 등록 — 전원 공통

### 6-1. 업무 1건 등록 예시 (C 담당)

1. **Create** → 우리 팀 Space → Work type `Story` 선택.
2. Summary: `보고서 질문에 근거 문서와 함께 답변 제공`
3. Description에 아래 내용을 입력한다.

```text
사용자 요구사항
연구원으로서 보고서에 질문하고 관련 근거 문서와 답변을 함께 받고 싶다.

구현 범위
허용된 샘플 보고서를 검색하고 근거 ID를 반환한다.

Acceptance Criteria (완료 조건)
- 질문에 관련 문서가 있으면 답변과 출처 ID를 반환한다.
- 근거가 없으면 근거 부족 상태를 표시한다.
- 존재하지 않는 출처 ID를 답변에 생성하지 않는다.
```

4. Parent 필드에서 `[AI] 검색 및 AI 기능 구현` Epic을 선택한다. Create 폼에서 Parent가 없다면 먼저 저장 후 Backlog에서 해당 업무의 `⋯` → Add parent 또는 Change parent를 선택하거나 Epic 패널로 업무를 드래그한다.
5. Assignee는 본인 또는 실제 담당자, Priority는 팀 합의 값으로 지정한다. Due date가 표시되면 예정일을 지정한다. 필드가 없으면 Description에 예정일을 적어 둔다.
6. Create 후 업무 Key가 생성되는지 확인한다.

### 6-2. 각자 추가 업무 등록

각 팀원은 자신이 맡은 Epic 아래에 다음 예시 업무 2건을 등록한다. 주제가 아직 확정되지 않았으므로 구체적인 기술/데이터는 추후 팀의 실제 계획에 맞춰 변경한다.

| Epic | 유형 | Summary | 담당 | 완료 조건 예시 | 목표일 예시 |
|---|---|---|---|---|---|
| PLAN | Story | 사용자 문제 및 MVP 요구사항 정의 | A | 사용자·핵심 기능·예외 조건 합의 | 12/07 |
| PLAN | Task | 통합 검증 기준 작성 | A | 정상/실패 테스트와 합격 기준 명시 | 12/09 |
| DATA | Task | 샘플 보고서 확보 및 정제 | B | 출처·권한·결측·중복 점검 | 12/08 |
| DATA | Task | DB 스키마 및 샘플 적재 | B | ID·자료형·조회 결과 검증 | 12/09 |
| AI | Story | 보고서 질문에 근거 문서와 함께 답변 제공 | C | 관련 근거·부재 조건 테스트 | 12/10 |
| AI | Task | 검색 품질 평가 데이터 구성 | C | 정답 근거 및 독립 평가 기록 | 12/09 |
| APP | Story | 사용자 질문을 Agent API로 전달 | D | 정상·오류 응답을 UI에 표시 | 12/10 |
| APP | Task | Tool 호출 및 결과 검증 연결 | D | Tool 2개 이상 실제 호출과 실패 처리 | 12/10 |

위 표의 AI Story는 6-1에서 이미 생성했다면 다시 만들지 않는다. 각 업무의 Description에는 무엇을 할지와 확인할 결과를 최소 한 줄씩 작성한다. 팀원이 만든 업무를 열고 Parent·Assignee를 서로 확인한다.

**확인:** Epic 4개, 표준 업무 총 8개, 각각 올바른 Parent 및 담당자. 예시 업무를 실제 완료된 개발 업무로 표시하지 않는다.

### 6-3. 여유가 있으면 Subtask와 의존관계

- 업무 상세에서 Add or create related work → Add a child work item(또는 Create subtask)를 선택하여 `샘플 입력 3건 확인` 등의 세부 작업을 등록한다.
- Tool 구현이 DB 적재에 의존한다면 업무 상세의 Link work item/Linked work items에서 `is blocked by`로 선행 업무를 연결한다. 메뉴 또는 해당 관계가 없으면 Description에 선행 업무 Key를 기록한다.

## 7. Backlog, Sprint, Board 사용

1. Backlog에서 업무들이 Epic별로 분류되고 담당자가 올바른지 확인한다.
2. 업무 순서를 드래그하여 우선순위를 조정한다. 선행 작업 및 실제 사용자 가치를 고려한다.
3. Scrum 템플릿에 기본 Sprint가 있다면 선택하고, 없다면 **Create sprint**를 선택한다.
4. 예시 Sprint 이름: `Sprint 1 - Agent MVP`, 목표: `사용자 질문 → 검색/업무 Tool → 응답의 작은 수직 흐름 검증`. 계획 기간은 2026.12.04~12.10 예시로 둔다. 팀의 실제 일정을 우선한다.
5. 우선순위가 높은 업무를 Sprint 영역으로 드래그한다. Epic 전체를 하나의 실행 업무로 배치할 필요는 없다.
6. 내일부터 정식 프로젝트를 진행할 예정이라면 오늘은 Sprint를 계획 상태로 두어도 된다. 연습용 Sprint를 별도로 시작할 경우 `Start sprint` → 목표/기간 확인 → Start. 시작일은 실제 시작 시점으로 갱신될 수 있다.
7. 활성 Sprint의 Board에서 연습용 업무의 상태를 To Do → In Progress로 이동해 본다. In Review는 팀이 설정한 경우만 존재한다. 검증하지 않은 실제 개발 업무를 Done으로 옮기지 않는다. 연습 후 원래 상태로 되돌린다.

공식 가이드: [Enable and manage sprints](https://support.atlassian.com/jira-software-cloud/docs/enable-sprints/), [Get started with team-managed spaces](https://support.atlassian.com/jira-software-cloud/docs/get-started-with-team-managed-projects/).

## 8. GitHub와 업무 연결

앞선 GitHub 실습의 실제 팀 Repository를 사용한다. Jira 업무 상세의 Description 또는 Comment에 관련 Repository URL과, 실제 PR이 존재하면 그 PR URL을 기록한다. 아직 해당 PR이 없다면 링크를 만들어 내지 않는다.

```text
Jira 업무 Key: (실제 생성된 Key)
Branch 예시: feat/T03-5-report-search
Commit 예시: feat: T03-5 implement report search
PR 제목 예시: T03-5 보고서 검색 기능 구현
검증: 테스트 결과 확인 후 기록
```

Key는 실제 Jira에서 생성된 값으로 변경한다. Jira-GitHub 자동 연동은 별도 권한과 앱 설정이 필요하므로 이번 실습에서 필수로 설정하지 않는다.

## 9. 완료 확인 — 화면으로 확인하면 된다

- [ ] 4인 팀이 같은 Jira 사이트와 Scrum Space에 접속한다.
- [ ] Epic 4개가 생성되었다.
- [ ] 팀원마다 표준 업무 2건을 생성하고 Epic을 Parent로 지정했다.
- [ ] 제목, 수행 내용, 완료 조건, 담당자 및 우선순위를 확인했다.
- [ ] Backlog에서 업무를 Epic별로 확인하고 Sprint 계획에 배치했다.
- [ ] 가능하면 연습용 상태 변경을 경험했다. 실제 GitHub Repository 주소를 기록했다.

실습은 Jira의 실제 화면에서 확인한다. 별도의 보고서 제출을 요구하지 않는다. 마지막 킥오프 미팅도 별도 산출물 없이 진행한다.

## 10. 자주 발생하는 문제

| 문제 | 확인 및 해결 |
|---|---|
| 사이트/프로젝트를 네 명이 각각 생성함 | 대표의 사이트로 통일하고 기존 계정으로 초대 수락. 유료 앱을 추가하지 않는다. |
| 가입 인증 메일 또는 초대 메일 없음 | 스팸함·주소 오타·메일 정책 확인, 대표가 사용자 관리에서 초대 상태 확인. |
| 프로젝트가 보이지 않음 / Access denied | 초대 계정, 사이트 URL, Jira 접근 권한, Space Access를 순서대로 확인. |
| Free가 아닌 Trial 표시 | Billing/Subscriptions에서 현재 제품 및 플랜 확인. 결제 정보를 추가하지 않고 관리자에게 확인. |
| Epic/Parent가 안 보임 | Space/Work type이 맞는지 확인. Backlog의 Epic panel, Add parent/Change parent 또는 관리자 Work types 설정 사용. |
| Backlog 또는 Sprint가 안 보임 | Team-managed Scrum 여부 확인. Space settings → Features 및 Add to navigation 확인. |
| 담당자 검색이 안 됨 | 사용자가 해당 사이트의 Jira 접근을 승인받고 초대를 수락했는지 확인. |
| Board가 비어 있음 | Scrum에서 활성 Sprint가 없거나 업무가 Sprint에 배치되지 않았을 수 있다. Backlog에서 계획을 확인. |
| In Review 열이 없음 | 기본 Workflow는 환경마다 다르다. 현 단계에서는 기본 상태를 사용하고 팀 합의 시 설정. |
| 서비스 접속/계정 인증 지연 | 강의자료 53페이지의 오프라인 Jira 모형에서 Epic, 업무, 담당자, 상태 변경을 연습하고 실제 사이트는 접속 가능할 때 이어서 진행. |

## 11. 공식 참고자료

- [Jira Free 가입](https://www.atlassian.com/try/cloud/signup?bundle=jira-softwareedition%3Dfree) · [Jira 요금제](https://www.atlassian.com/ko/software/jira/jira/pricing)
- [공간 생성](https://support.atlassian.com/jira-software-cloud/docs/create-a-new-project/)
- [팀원 접근](https://support.atlassian.com/jira-software-cloud/docs/add-people-to-team-managed-projects/)
- [Epic 및 Parent 관리](https://support.atlassian.com/jira-software-cloud/docs/manage-epics-in-team-managed-projects/)
- [업무 및 Subtask 생성](https://support.atlassian.com/jira-software-cloud/docs/create-a-work-item-and-a-subtask/)
- [Backlog 활성화](https://support.atlassian.com/jira-software-cloud/docs/enable-the-backlog/)
- [Sprint 활성화·시작·계획](https://support.atlassian.com/jira-software-cloud/docs/enable-sprints/)

---
한로 강민준 · 생성형 AI·LLM 및 RAG 엔지니어링 · DAY 34
