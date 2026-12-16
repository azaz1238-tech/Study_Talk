# 개발 로그 (devlog)

> 날짜마다 한 칸. 작업이 하나 끝날 때마다 아래 항목에 한 줄씩 더한다.
> 명세를 바꾸는 결정이면 `docs/SPEC.md` 변경 이력에도 적는다.

<!-- 칸 양식
## YYYY-MM-DD (N일 차)
- 한 일:
- 결정:
- 문제와 해결:
- 확인한 것:
- 확인 안 한 것:
- 다음 할 일:
-->

## 2026-12-16 (1일 차)
- 한 일:
  - 문서 파일을 `docs/`로 옮기고, 계획 문서를 `docs/GUIDE.md` 하나로 통일 (PLAN.md 내용 취합, 쓰지 않는 워크플로 문서 2개 삭제)
  - 루트에 `CLAUDE.md` 작성 (GUIDE.md 템플릿 기준)
  - `.env`, `.env.example` 작성 (`GOOGLE_API_KEY` 자리만, BOM 없는 UTF-8)
  - `git init`, GitHub 저장소 `azaz1238-tech/Study_Talk` 연결 (원격 README 커밋 위에 맞춤, 아직 내 커밋 없음)
  - `docs/devlog.md` 작성, 결정 사항은 선택 카드로 묻기 규칙을 `CLAUDE.md`에 추가
  - `docs/SPEC.md` v1.0 초안 작성 (1일 차 ①②: §1 개요 ~ §7 구조, 수용 기준, Tool 명세, 안내 문구 표)
- 결정:
  - 기능 ID는 GUIDE.md 번호 사용. P1 = F-09 대화 기록, F-10 문제 풀고 채점 / P2 = F-11 내려받기
  - Claude 규칙은 루트 `CLAUDE.md` 한 곳에만 둔다
  - 시연 교안: 직접 만든 Markdown (`data/sample_lecture.md`)
  - P1은 F-10 문제 풀고 채점을 먼저
  - 일정: 2026-12-16 ~ 12-18, 하루 8시간 (오늘이 1일 차)
  - 첫 커밋은 폴더 이름을 바꾼 뒤에 한다
  - 중복 등록 판단은 파일 내용 해시, 질문 최대 1,000자
- 문제와 해결:
  - 폴더 이름 `StudyTalk` → `Study_Talk` 변경이 "사용 중" 오류로 실패 → VS Code를 닫고 직접 바꾸기로 함. 바꾼 뒤 `.venv` 다시 만들어야 함
  - PowerShell이 `.env`에 BOM을 붙임 → python-dotenv가 키를 못 읽을 수 있어 BOM 없이 다시 저장
- 확인한 것:
  - `.env`가 `git status`에 안 나옴 (`.gitignore` 적용)
  - `.env` 앞에 BOM 없음
  - 지운 문서를 가리키는 링크가 남아 있지 않음
- 확인 안 한 것:
  - 실제 API 키 발급·입력, 키로 Gemini 호출
  - `requirements.txt` 패키지가 `.venv`에 설치되어 있는지
  - `.vscode/`를 커밋할지 여부
- 다음 할 일:
  - ~~폴더 이름 변경 → `.venv` 다시 만들기~~ (완료, 아래 참고)
  - ~~첫 커밋·push (`.vscode/` 포함 여부 결정)~~ (완료, 아래 참고)
  - `docs/SPEC.md` 초안 검토 (특히 §3 수용 기준, §6.3 안내 문구)
  - `data/sample_lecture.md` 작성, `docs/architecture.md` 작성 (1일 차 ③)

### 추가 작업: `.venv` 다시 만들기
- 한 일: 폴더 이름 변경(`StudyTalk` → `Study_Talk`) 후 `.venv` 삭제·재생성 (Python 3.12.10), `requirements.txt` 설치
- 결정: 경로가 깨진 `.venv`는 고치지 않고 지우고 다시 만든다 (선택 카드로 결정)
- 문제와 해결: 옛 `.venv`는 `python.exe`는 동작했지만 `streamlit.exe`·`pytest.exe`·`pip.exe`가 출력 없이 실패, `activate`도 옛 경로를 가리킴 → 재생성으로 해결
- 확인한 것: `streamlit version`(1.68.0)·`pytest --version`(9.2.0)·`pip --version` 정상, `activate.bat`이 새 경로, `pip check` 이상 없음, 설치 목록이 `requirements.txt` 134개와 일치, langchain·langchain_google_genai·chromadb·streamlit·dotenv import 성공
- 확인 안 한 것: VS Code가 새 `.venv` 인터프리터를 선택했는지, API 키로 Gemini 호출
- 다음 할 일: 첫 커밋·push (`.vscode/` 포함 여부 결정)

### 추가 작업: 첫 커밋·push
- 한 일: 문서(`docs/`), `CLAUDE.md`, `.env.example`, `.gitignore`, `requirements.txt`, `.vscode/settings.json` 첫 커밋 후 `origin/main`에 push
- 결정: `.vscode/settings.json`은 커밋에 포함 (`python.terminal.useEnvFile`만 있고 비밀 정보 없음, 선택 카드로 결정)
- 확인한 것: 커밋 전에 `.env`가 스테이징 목록에 없음, 커밋할 파일에 API 키 형태의 문자열 없음
- 다음 할 일: `docs/SPEC.md` 초안 검토, `data/sample_lecture.md`·`docs/architecture.md` 작성

### 추가 작업: 발표·시연 제외로 명세 수정
- 한 일: `docs/SPEC.md`·`docs/GUIDE.md`에서 시연 관련 내용 수정 (성공 기준, 샘플 교안 용도, F-10 우선 이유, 3일 차 ⑥⑦ 일정, 문제 대응 표, 제출 체크리스트), SPEC 변경 이력에 기록
- 결정:
  - 발표·시연은 하지 않고 확인 테스트만 한다
  - 3일 차 ⑥⑦ 2H → 최종 확인 1H(새 폴더에서 README대로 실행·`pytest -v`·`v1.0` 태그) + 여유 1H (선택 카드)
  - P1은 그대로 F-10 먼저. 이유를 "시연 효과" → "정답 여부를 코드로 확인할 수 있어 테스트하기 쉬움"으로 변경 (선택 카드)
  - `data/sample_lecture.md`는 개발 확인·테스트(T1~T4)용
- 확인한 것: 두 문서에 "시연"이 남은 곳은 "하지 않는다"는 문장뿐
- 확인 안 한 것: 제출 체크리스트의 "시연 자료"가 외부에서 정한 필수 조건인지 (필수라면 되돌려야 함)
- 커밋: 이 수정을 커밋함 (push는 안 함)
- 다음 할 일: ~~`data/sample_lecture.md` 작성~~ (완료, 아래 참고), `docs/architecture.md` 작성, SPEC 초안 검토

### 추가 작업: push, 샘플 교안 작성
- 한 일:
  - '발표·시연 제외' 커밋(`8a08909`) push
  - `data/sample_lecture.md` 작성: 웹 서비스 인증 기초 (1 인증과 인가 · 2 세션 · 3 토큰과 JWT 흐름 · 4 JWT 구조 · 5 서명 알고리즘 · 6 저장 위치 · 7 액세스/리프레시 토큰 · 8 보안 체크리스트 · 9 정리 표)
- 결정: 교안은 웹 인증 한 주제로 4,625자. 문제 출제가 가능하도록 숫자·용어가 분명한 사실(401/403, 점 3부분, HS256/RS256, exp 등)을 넣음
- 문제와 해결: 콘솔 출력이 cp949라 한국어·`—` 출력에서 `UnicodeEncodeError` → `PYTHONIOENCODING=utf-8`로 실행해 해결. 이후 콘솔 확인 코드에서도 같은 문제가 날 수 있음
- 확인한 것: SPEC §5 설정(800자/100자)으로 나누면 조각 7개(570~786자), 모든 조각에 "JWT" 포함, "날씨"·"기온"·"비가" 0회, BOM 없음
- 확인 안 한 것: 실제 임베딩·검색 결과("JWT" 검색 시 3·4절 조각이 위에 오는지), 문제 5개 출제가 자연스러운지
- 다음 할 일: ~~`docs/architecture.md` 작성~~ (완료, 아래 참고), Gemini 호출 확인, SPEC 초안 검토

### 추가 작업: `docs/architecture.md` 작성
- 한 일: `docs/architecture.md` 작성 (1 전체 구성도 · 2 호출 규칙 · 3 문서 등록/질문 처리 순서도 · 4 파일별 역할 · 5 데이터와 외부 서비스, 질문당 Gemini 호출 수). SPEC §7·결정 기록·변경 이력, GUIDE 2장 호출 방향 문장 수정
- 결정: 중간 층을 건너뛰는 호출은 허용하고 거꾸로만 금지 (선택 카드. 학습용으로 어느 쪽이 나은지 묻고 설명 들은 뒤 결정). 건너뛰는 곳은 문서 등록 `app.py`→`rag.py`, 문서 미등록 검사 `agent.py`→`rag.py` 두 곳
- 확인한 것: 수정한 문장이 각 문서에 한 번씩만 있었음, Mermaid 블록 3개
- 확인 안 한 것: Mermaid 그림이 GitHub·VS Code에서 오류 없이 그려지는지 (렌더링 도구 없음), SPEC 앵커 링크가 GitHub에서 맞게 이동하는지
- 발견: GUIDE 0.3 "텍스트 추출이 가능한 PDF만 지원"이 SPEC(§1 범위: PDF와 Markdown)과 다름 → 아직 안 고침
- 다음 할 일: ~~Gemini 호출 확인~~ (완료, 아래 참고), SPEC 초안 검토

### 추가 작업: Gemini 호출 확인
- 한 일: `.env` 키로 LLM·임베딩을 한 번씩 호출 (임시 스크립트, 프로젝트에 넣지 않음). 키로 쓸 수 있는 모델 목록 조회, 후보 3개 Tool 호출 비교. SPEC §5·결정 기록·변경 이력, GUIDE 기술 스택 표·config 예시의 모델 이름 수정
- 결정: LLM은 `gemini-3.5-flash-lite` (선택 카드). 임베딩은 `models/gemini-embedding-001` 그대로
- 문제와 해결: `gemini-2.5-flash`가 404 "no longer available to new users" (모델 목록에는 나오지만 호출은 막힘) → 후보 비교 후 교체
- 확인한 것:
  - 키를 `.env`에서 읽음 (앞 4글자만 출력)
  - 임베딩 성공, 벡터 길이 3072
  - Tool 호출 비교 ("업로드한 문서에서 JWT 인증 방식 설명해줘"): 3.5-flash-lite 4.5초 / 3.5-flash 9.9초 / 3.8-flash 76.8초, 셋 다 `search_docs(query="JWT 인증 방식")` 호출
  - `gemini-3.5-flash-lite`로 "JWT가 뭐야?" 일반 답변 성공 (GUIDE 1일 차 2단계 기준 통과)
  - Google 공식 문서상 3.5-flash-lite는 무료 등급에서 무료
- 확인 안 한 것: 무료 등급 하루 한도 정확한 숫자 (포럼에 500회라는 사용자 글만 있음), 이 키의 프로젝트가 무료 등급인지 (AI Studio에서 직접 확인 필요), 모델별 답변 품질 비교
- 다음 할 일: SPEC 초안 검토, ~~`config.py` 만들기 (GUIDE 1일 차 1단계)~~ (완료, 아래 참고)

### 추가 작업: `config.py` (GUIDE 1일 차 1단계)
- 한 일: `config.py` 작성. `.env`에서 `GOOGLE_API_KEY` 읽기, SPEC §5 값(LLM·임베딩 모델, 조각 800/100, k 4, 질문 1,000자, 문서 3개), `chroma_db/`·프롬프트 경로. `python config.py`로 값 확인 출력
- 결정:
  - 경로는 `config.py` 위치 기준 절대 경로로 만든다 (어느 폴더에서 실행해도 같은 `.env`·`chroma_db/`를 쓰게)
  - 키가 없어도 import 시 오류를 내지 않는다 (LLM 없는 테스트 T5~T7이 키 없이 돌게). 확인 출력에서 "없음"으로 알려 줌
  - 콘솔 확인 출력은 `sys.stdout.reconfigure(encoding="utf-8")`로 cp949 깨짐 방지
  - 컬렉션 이름 `lecture`는 SPEC §5대로 `rag.py`에 둔다
- 확인한 것: `python config.py` → 키 앞 4글자·길이와 설정값 출력 (키 전체는 출력 안 함), `C:/`에서 실행해도 같은 `.env`·`chroma_db` 경로, `import config` 시 아무것도 출력하지 않음
- 확인 안 한 것: `.env`가 없을 때 "없음" 안내가 나오는지 (실제 `.env`를 건드리지 않으려고 안 해 봄)
- 다음 할 일: `rag.py` `load_and_split()` (GUIDE 1일 차 3단계, 2단계 Gemini 호출은 완료), ~~SPEC 초안 검토~~ (완료, 아래 참고)

### 추가 작업: SPEC 검토 완료
- 한 일: 사용자가 `docs/SPEC.md` 검토 (수정 사항 없음). 제목을 "v1.0 초안" → "v1.0 (확정)"으로, 변경 이력에 한 줄. GUIDE 0.3 "PDF만 지원" → "PDF와 Markdown만 지원"으로 SPEC과 맞춤
- 결정 (선택 카드):
  - SPEC v1.0 확정. 이후 변경은 변경 이력에 기록
  - GUIDE 0.3을 SPEC에 맞춤
  - 제출 체크리스트의 "시연 자료"는 필수 아님 → "테스트 결과"로 둔 현재 상태 유지
- 확인한 것: 수정한 문장이 각 문서에 한 번씩만 있었음
- 다음 할 일: ~~`rag.py` `load_and_split()` (GUIDE 1일 차 3단계)~~ (완료, 아래 참고)

### 추가 작업: `rag.py` (GUIDE 1일 차 3·4·5단계)
- 한 일: 단계마다 콘솔 확인하며 작성
  - 3단계 `load_and_split()`: PDF(쪽마다, 쪽 번호 1부터)·MD 읽기 → 800/100자 조각 → 메타데이터 `source`·`page`(PDF만)·`file_hash`
  - 4단계 `get_store()`·`build_index()`·`is_registered()`·`list_docs()`·`has_docs()`: 해시로 중복 검사, 조각 id `해시-번호`, 임베딩 오류 시 일부 저장분 삭제
  - 5단계 `search()`: 문서 없으면 빈 목록, 있으면 k(4)개
  - 사용자 안내용 오류 `DocumentError` (문구는 SPEC §6.3)
- 결정:
  - 파일 읽기에 `langchain_community` 로더 대신 `pypdf`·`Path.read_text` 직접 사용 (`langchain-community` 지원 종료 경고. 새 라이브러리 아님). GUIDE 예시 코드와 다름
  - 업로드 파일용으로 `name` 인자를 둠 (임시 파일로 저장해도 출처에 원래 파일명)
  - `.pdf`·`.md` 외 확장자는 "PDF 또는 Markdown 파일만 등록할 수 있습니다: {파일명}" (업로드 창에서 이미 막히므로 SPEC §6.3에는 없음, 안전장치)
- 문제와 해결: `langchain_community` import 시 DeprecationWarning → 위처럼 로더 교체로 해결
- 확인한 것:
  - 샘플 교안 → 조각 7개, 첫 조각 메타데이터 `{'source': 'sample_lecture.md', 'file_hash': 'c8fbe3e76b11fa32'}`
  - 빈 MD·글자 없는 PDF → "텍스트를 추출할 수 없는 파일입니다: {파일명}", `.txt` → 거부, 직접 만든 2쪽 PDF → 쪽 번호 1·2
  - 첫 등록 `added` 7조각, 두 번째 `duplicate`(임베딩 생략), 프로그램 다시 켜도 7조각 유지, `chroma_db/`는 git에 안 잡힘
  - 임베딩 오류 흉내(1조각 저장 후 예외) → "잠시 후 다시 시도해 주세요", 조각 수 8 → 7로 되돌아감
  - "JWT 구조" 검색 → 거리 0.417(4절 페이로드)·0.453(3절 JWT) 순, "오늘 날씨 어때?" → 거리 0.85 이상 (그래도 조각 4개는 나옴)
  - 빈 DB(임시 폴더) → `has_docs` False, `search` 빈 목록
- 확인 안 한 것: 한국어 PDF·실제 스캔본 PDF (직접 만든 영문 PDF만 확인), 실제 429 오류 상황, 파일 여러 개 등록
- 메모: 벡터 검색은 상관없는 질문에도 조각을 돌려준다 → T4("찾을 수 없습니다")는 시스템 프롬프트가 맡는다. 거리 기준값으로 거르는 방법은 필요하면 3일 차에 검토. `requirements.txt`의 `langchain-community`는 지금 안 쓰지만 그대로 둠
- 다음 할 일: `tools.py` `search_docs` (GUIDE 1일 차 6단계)
