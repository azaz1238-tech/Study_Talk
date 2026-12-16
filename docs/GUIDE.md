# 스터디톡 (StudyTalk) — 강의 교안 기반 AI 학습 도우미 · 3일 따라 하기 가이드

> 작성일: 2026-12-16 | 이 문서를 위에서부터 순서대로 따라 하면 된다.
> 근거: 미니 프로젝트 안내 문서의 ① 03번 주제 명세 ② 6장 3일 수행 일정 ③ 7장 공통 디렉터리 구조. 여기에 Gemini API와 Claude 작업 방식을 맞췄다.
> 조건: 1인 · 3일(하루 8시간) · Python · Gemini API · Claude와 함께 작업. 계획 문서는 이것 하나다.

---

## 0. 무엇을 만드나

강의 교안을 등록하면 해당 내용을 기반으로 **질문에 답변하고, 요약하고, 연습문제를 출제하는 AI Agent**.

### 0.1 기술 스택 (안내 문서 + 이번 선택)

| 기술 | 역할 | 이번 프로젝트에서 쓰는 것 |
| --- | --- | --- |
| LangChain | 문서 처리 및 Agent 구성 | `langchain`, `langchain-community`, `langchain-text-splitters` |
| ChromaDB | 벡터 데이터 저장 및 검색 | `langchain-chroma` (로컬 `chroma_db/` 폴더) |
| Embedding Model | 문서 벡터 변환 | Gemini `models/gemini-embedding-001` |
| LLM | 답변 생성, Tool 선택 | Gemini Flash 계열 (`gemini-3.5-flash-lite`) |
| Streamlit | 문서 업로드 및 채팅 | `streamlit` |
| 테스트 | 정상·예외 테스트 | `pytest` |

### 0.2 필수 구현 기능 (안내 문서 그대로)

| ID | 기능 | 담당 파일 |
| --- | --- | --- |
| F-01 | PDF 또는 Markdown 문서 등록 | `rag.py`, `app.py` |
| F-02 | 문서 임베딩 및 벡터 저장 | `rag.py` |
| F-03 | 문서 기반 질의응답 (문서 검색 Tool) | `tools.py` |
| F-04 | 문서 요약 (문서 요약 Tool) | `tools.py` |
| F-05 | 객관식 문제 생성 (문제 출제 Tool) | `tools.py` |
| F-06 | 답변 근거 표시 | `tools.py`, `app.py` |
| F-07 | Agent가 요청 유형을 판단해 Tool 선택 | `agent.py` |
| F-08 | Agent 작업 과정·도구 호출 내역 표시 (공통 필수) | `agent.py`, `app.py` |

위 F-01~F-08은 모두 **P0**(필수)다. 아래는 P0 게이트(2일 차 끝)를 통과한 뒤 시간이 남을 때만 한다.

| ID | 기능 | 우선순위 | 비고 |
| --- | --- | --- | --- |
| F-09 | 대화 기록 유지 (이전 질문 이어서 묻기) | P1 | |
| F-10 | 출제한 문제를 화면에서 풀고 채점 | P1 | 정답 여부를 코드로 확인 가능 |
| F-11 | 문제를 Markdown으로 내려받기 | P2 | |
| — | 이미지 OCR, 복잡한 표, 로그인, 배포, 여러 사용자 | Won't | 0.3 범위 제한 |

### 0.3 개발 범위 제한

- 문서 1~3개
- 텍스트 추출이 가능한 PDF와 Markdown만 지원
- 이미지 OCR 및 복잡한 표 분석 제외
- 로그인, 회원가입, 배포 제외

### 0.4 Agent 처리 과정

```mermaid
flowchart TD
    A[강의 문서 업로드] --> B[문서 분할]
    B --> C[임베딩]
    C --> D[(ChromaDB)]
    E[사용자 질문] --> F[AI Agent]
    F --> G{요청 유형 판단}
    G --> H[문서 검색 Tool]
    G --> I[문서 요약 Tool]
    G --> J[문제 출제 Tool]
    H --> D
    I --> D
    J --> D
    D --> K[LLM 응답 생성]
    K --> L[답변 및 근거 출력]
```

**핵심 학습 목표 — RAG 파이프라인과 Agent의 도구 선택 기능**

---

## 1. 시작 전에 알아둘 개념 3개

- **LLM**: 글을 읽고 쓰는 모델(Gemini). 혼자서는 내 문서를 모른다.
- **Tool**: 내가 만든 파이썬 함수. 예: `search_docs("JWT")` → 내 문서에서 JWT 부분을 찾아 돌려준다.
- **Agent**: LLM에게 Tool 목록과 설명을 주고 "질문을 보고 어떤 Tool을 쓸지 네가 정해"라고 맡긴 것.
  1. 사용자가 질문한다
  2. LLM이 Tool 목록을 보고 하나를 고른다 (예: `search_docs`, 입력 `"JWT"`)
  3. 코드가 그 함수를 실행한다
  4. 결과를 다시 LLM에게 준다
  5. LLM이 최종 답을 쓴다

**RAG** = 검색(Retrieval)해서 찾은 문서 조각을 프롬프트에 붙여(Augmented) 답을 만든다(Generation). 이 프로젝트에서는 Tool 안에서 일어난다.

---

## 2. 디렉터리 구조 (안내 문서 7장 기준)

```
Study_Talk/
├── app.py                  # 사용자 인터페이스 (Streamlit)
├── agent.py                # AI Agent 구현 (Gemini + Tool 연결, 호출 내역 추출)
├── tools.py                # Agent가 사용하는 도구 3개
├── rag.py                  # [추가] 문서 읽기·분할·임베딩·ChromaDB 저장/검색
├── config.py               # 환경 설정 (모델 이름, 조각 크기, 경로, 키 읽기)
│
├── prompts/
│   └── system_prompt.txt   # 시스템 프롬프트 (Agent 역할, Tool 선택 규칙)
│
├── data/
│   └── sample_lecture.md   # 샘플 교안, 직접 작성 (sample.csv 대신)
│
├── tests/
│   └── test_tools.py       # 기능 테스트 (정상·예외 5건 이상)
│
├── docs/
│   ├── GUIDE.md            # 이 문서 (3일 계획·따라 하기)
│   ├── devlog.md           # 개발 로그 (날짜별 한 일·결정·확인한 것)
│   ├── architecture.md     # 시스템 구성도 (위 0.4 그림 + 파일별 역할)
│   ├── test_result.md      # 테스트 결과
│   └── SPEC.md             # [추가] 기능 ID·수용 기준 (Claude에게 주는 기준)
│
├── CLAUDE.md               # [추가] Claude 작업 규칙
├── .env                    # API Key (GitHub 등록 제외)
├── .env.example            # 환경변수 예시
├── .gitignore              # .env, chroma_db/, __pycache__/, .venv/
├── requirements.txt
└── README.md
```

`[추가]` 표시는 권장 구조에 덧붙인 파일이다. 문서 처리 코드가 길어서 `tools.py`에서 `rag.py`로 분리했다.

**파일끼리 부르는 방향:** `app.py` → `agent.py` → `tools.py` → `rag.py` → `config.py`. 반대 방향으로는 부르지 않는다. 중간 층을 건너뛰는 호출(문서 등록 `app.py` → `rag.py`)은 괜찮다. 자세한 규칙은 `docs/architecture.md` 2장.

---

## 3. 1일 차 — 기획 및 핵심 기능 구현 (8H)

**1일 차 완료 목표 — 콘솔 환경에서 Agent가 최소 1개의 Tool을 호출하고 결과를 반환한다.**

| 시간 | 수행 내용 | 산출물 |
| --- | --- | --- |
| 1H | 프로젝트 주제 선정 및 문제 정의 | `README.md` 개요, `docs/SPEC.md` §1 |
| 1H | 기능 명세 및 Agent 역할 정의 | `docs/SPEC.md` §2~3, `CLAUDE.md` |
| 1H | Agent 처리 흐름 설계 | `docs/architecture.md` (Mermaid) |
| 1H | 개발 환경 구축 및 GitHub 설정 | 저장소, `.env`, `requirements.txt` |
| 2H | LLM API 연동 및 기본 Agent 구현 | `config.py`, `rag.py` |
| 2H | 데이터 준비 및 Tool 구현 | `data/`, `tools.py`의 `search_docs`, `agent.py` |

`docs/SPEC.md` 전체 목차 (①②에서 §1~3을 쓰고, 나머지는 만들면서 채운다):

| 절 | 내용 |
| --- | --- |
| §1 개요 | 문제, 사용자, 목표, 성공 기준, 제외 범위 |
| §2 기능 목록 | 0.2 표 (기능 ID, 우선순위), 기능마다 "학습자로서 ~하고 싶다" 한 줄 |
| §3 수용 기준 | 기능마다 정상 1 + 실패 1, 예외 입력 / 빈 상태 / 안내 문구 |
| §4 Tool 명세 | Tool 3개의 이름·입력·출력·docstring·실패 시 반환값 (1일 차 ③ 표) |
| §5 데이터 | ChromaDB 컬렉션 이름, 조각 크기·겹침, 메타데이터(파일명, 쪽) |
| §6 화면 | 구역 4개, 빈·로딩·오류 상태 문구 (2일 차 ④ 표) |
| §7 구조 | `docs/architecture.md` 링크, 결정 기록(날짜·이유) |
| 변경 이력 | 날짜·바꾼 내용·이유 한 줄씩 |

### 1일 차 ① 문제 정의 (1H)

`docs/SPEC.md`에 아래를 쓴다. 길게 쓰지 않는다.

```markdown
## 1. 개요
- 문제: 강의 교안이 길어서 필요한 내용을 찾고 복습하기 어렵다
- 사용자: 교안으로 공부하는 학습자 (1명)
- 목표: 교안을 올리면 근거와 함께 답하고, 요약하고, 문제를 내준다
- 성공 기준: 질문·요약·출제가 화면에서 동작하는 것을 확인, 테스트 5건 이상 통과
- 제외: OCR, 복잡한 표, 로그인, 배포
```

### 1일 차 ② 기능 명세 (1H)

`docs/SPEC.md` §2에 0.2의 기능 표를 옮기고, §3에 기능마다 정상 1개 + 실패 1개를 적는다.

```markdown
### F-03 문서 기반 질의응답
- 정상: 문서가 등록되어 있고 / "JWT 인증 방식 설명해줘"라고 물으면 / 문서 내용으로 답하고 근거(파일명, 쪽)를 보여준다
- 실패: 문서에 없는 내용을 물으면 / "업로드한 문서에서 찾을 수 없습니다"라고 답한다 (지어내지 않는다)
- 예외 입력: 빈 질문, 아주 긴 질문 / 문서 미등록 상태
```

Claude 작업 규칙은 루트의 [`CLAUDE.md`](../CLAUDE.md)에 있다 (기준 문서, 스택, 폴더 구조, 키 관리, 한 단계씩 만들기). 규칙을 바꾸면 그 파일만 고친다.

### 1일 차 ③ 처리 흐름 설계 (1H)

`docs/architecture.md`에 0.4 그림을 붙이고, Tool 이름을 확정한다.

| Tool | 언제 쓰나 (docstring에 그대로) | 입력 | 출력 |
| --- | --- | --- | --- |
| `search_docs` | 문서 내용에 대한 질문에 답할 때 | 질문 문자열 | 관련 조각 + 출처 |
| `summarize_docs` | 문서 전체나 특정 주제의 요약을 요청할 때 | 주제(없으면 전체) | 요약문 |
| `make_quiz` | 문제·퀴즈 출제를 요청할 때 | 주제, 문제 수 | 객관식 문제 (보기 4개, 정답, 해설) |

### 1일 차 ④ 개발 환경 (1H)

1. [Google AI Studio](https://aistudio.google.com)에서 API 키 발급 (카드 등록 없음)
2. GitHub에 저장소 만들고 2장 구조대로 빈 파일 생성
3. 가상환경과 패키지

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   /   Mac·Linux: source .venv/bin/activate
pip install langchain langchain-google-genai langchain-chroma langchain-community langchain-text-splitters pypdf streamlit python-dotenv pytest
pip freeze > requirements.txt   # 버전 고정
```

4. `.env`와 `.env.example`

```
# .env.example
GOOGLE_API_KEY=여기에_키
```

5. `.gitignore`에 `.env`, `chroma_db/`, `.venv/`, `__pycache__/` 넣고 첫 커밋

### 1일 차 ⑤ LLM 연동 + 문서 넣기 (2H)

아래 순서로 **한 칸씩 콘솔에서 확인하고** 넘어간다. Claude에게는 "docs/GUIDE.md 1일 차 ⑤의 1번만 만들어줘"처럼 한 칸씩 요청한다.

| 칸 | 만들 것 | 파일 | 확인 방법 |
| --- | --- | --- | --- |
| 1 | `.env`에서 키 읽기, 모델 이름·조각 크기 설정 | `config.py` | `python config.py` 해서 키 앞 4글자 출력 |
| 2 | Gemini 한 번 호출 | 임시 `python -c` 또는 `agent.py` 맨 아래 | "JWT가 뭐야?"에 답이 나옴 |
| 3 | PDF/MD 읽기 → 조각 나누기 | `rag.py` `load_and_split()` | 조각 개수와 첫 조각 내용, 쪽 번호 출력 |
| 4 | 임베딩 → ChromaDB 저장 | `rag.py` `build_index()` | `chroma_db/` 폴더 생김, 저장 개수 = 조각 개수 |
| 5 | 검색만 해보기 (LLM 없이) | `rag.py` `search()` | "JWT" 검색 → 관련 조각 3개와 쪽 번호 출력 |

참고용 뼈대 (설치된 버전에 따라 이름이 다를 수 있으니 Claude에게 확인받는다):

```python
# config.py
import os
from dotenv import load_dotenv
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
LLM_MODEL = "gemini-3.5-flash-lite"
EMBED_MODEL = "models/gemini-embedding-001"
CHUNK_SIZE, CHUNK_OVERLAP = 800, 100
CHROMA_DIR = "chroma_db"
```

```python
# rag.py (핵심만)
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
import config

def get_store():
    emb = GoogleGenerativeAIEmbeddings(model=config.EMBED_MODEL)
    return Chroma(collection_name="lecture", embedding_function=emb,
                  persist_directory=config.CHROMA_DIR)
```

> **무료 한도 주의:** 임베딩은 한 번 저장하면 다시 하지 않는다. 같은 파일을 또 올리면 건너뛰도록 만든다.

### 1일 차 ⑥ 첫 Tool + Agent (2H)

| 칸 | 만들 것 | 파일 | 확인 방법 |
| --- | --- | --- | --- |
| 6 | 검색 결과를 돌려주는 `search_docs` Tool | `tools.py` | 함수를 직접 호출해 결과 확인 |
| 7 | 시스템 프롬프트 | `prompts/system_prompt.txt` | 아래 예시 |
| 8 | Agent 만들고 Tool 1개 연결 | `agent.py` `ask(question)` | 질문하면 로그에 `search_docs` 호출이 찍힘 |

```python
# tools.py (핵심만)
from langchain.tools import tool
import rag

@tool
def search_docs(query: str) -> str:
    """업로드한 강의 문서에서 질문과 관련된 내용을 찾는다.
    문서 내용에 대한 질문에 답할 때 사용한다."""
    docs = rag.get_store().similarity_search(query, k=4)
    if not docs:
        return "관련 내용을 찾지 못했습니다."
    return "\n\n".join(
        f"[출처: {d.metadata.get('source')} p.{d.metadata.get('page', '-')}]\n{d.page_content}"
        for d in docs)
```

```text
# prompts/system_prompt.txt
너는 강의 교안 학습 도우미다.
- 문서 내용 질문 → search_docs, 요약 요청 → summarize_docs, 문제 출제 요청 → make_quiz 를 사용한다.
- 반드시 Tool이 돌려준 문서 내용만 근거로 답한다. 문서에 없으면 "업로드한 문서에서 찾을 수 없습니다"라고 답한다.
- 답변 끝에 근거(파일명, 쪽)를 적는다.
- 한국어로 답한다.
```

```python
# agent.py (핵심만, LangChain 1.x 기준)
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
import config
from tools import search_docs

llm = ChatGoogleGenerativeAI(model=config.LLM_MODEL)
SYSTEM = open("prompts/system_prompt.txt", encoding="utf-8").read()
agent = create_agent(llm, tools=[search_docs], system_prompt=SYSTEM)

def ask(question: str):
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return result["messages"]   # 마지막 메시지가 최종 답, 중간에 Tool 호출 기록

if __name__ == "__main__":
    for m in ask("JWT 인증 방식 설명해줘"):
        print(type(m).__name__, getattr(m, "tool_calls", ""), str(m.content)[:200])
```

**✅ 1일 차 끝 점검:** `python agent.py` 실행 시 출력에 `search_docs` 호출과 문서 근거가 있는 답이 보이면 성공. 커밋 `feat(F-03): search_docs Tool과 Agent 연결`.

---

## 4. 2일 차 — AI Agent 개발 및 서비스 통합 (8H)

**2일 차 완료 목표 — 사용자가 화면에서 입력하고 최종 결과를 확인할 수 있다.**

| 시간 | 수행 내용 | 산출물 |
| --- | --- | --- |
| 2H | 프레임워크별 핵심 기능 구현 | `tools.py`의 `summarize_docs`, `make_quiz` |
| 2H | Agent와 Tool 통합 | `agent.py` Tool 3개 연결, 호출 내역 추출 |
| 1H | 프롬프트 작성 및 개선 | `prompts/system_prompt.txt` |
| 2H | Streamlit UI 구현 | `app.py` |
| 1H | 전체 기능 통합 및 실행 | MVP |

### 2일 차 ① Tool 2개 추가 (2H)

- `summarize_docs(topic="")`: 주제가 있으면 관련 조각을, 없으면 앞쪽 조각 여러 개를 모아 LLM으로 요약해서 돌려준다.
- `make_quiz(topic="", count=5)`: 관련 조각을 모아 LLM에게 "객관식 N문제, 보기 4개, 정답, 해설" 형식으로 만들게 한다. 개수가 너무 크면(예: 10 초과) 10으로 줄인다.
- 확인: 각 함수를 콘솔에서 직접 불러 결과 형식을 본다.

### 2일 차 ② Agent 통합 + 호출 내역 (2H)

1. `agent.py`의 `tools=[...]`에 3개를 모두 넣는다.
2. 아래 3개 질문으로 Agent가 맞는 Tool을 고르는지 확인한다.

| 질문 | 불려야 하는 Tool |
| --- | --- |
| "JWT 인증 방식에 대해서 설명해줘." | `search_docs` |
| "업로드한 문서에서 중요한 내용을 요약해줘." | `summarize_docs` |
| "이 문서를 기반으로 객관식 문제 5개를 출제해줘." | `make_quiz` |

3. `ask()`가 **최종 답과 호출 내역을 따로** 돌려주게 바꾼다. 호출 내역 = 메시지 중 `tool_calls`가 있는 것(이름·입력)과 Tool 결과 메시지(결과 앞부분)를 순서대로 모은 리스트.

```python
def ask(question: str) -> dict:
    ...
    return {"answer": 최종_답, "steps": [{"tool": 이름, "input": 입력, "output": 결과_앞부분}, ...]}
```

> Agent가 엉뚱한 Tool을 고르면 먼저 **docstring**을 고친다. "언제 쓰는지"를 분명히 쓰면 대부분 해결된다.

### 2일 차 ③ 프롬프트 개선 (1H)

- 문서에 없는 질문("오늘 날씨 어때?")에 지어내지 않는지 확인
- 근거 표시 형식이 매번 같은지 확인
- 고친 내용은 `docs/SPEC.md` 맨 아래 "변경 이력"에 한 줄

### 2일 차 ④ Streamlit 화면 (2H)

화면 1개, 구역 4개:

| 구역 | 내용 |
| --- | --- |
| 사이드바 | 파일 업로드(PDF, MD, 최대 3개), "문서 등록" 버튼, 등록된 문서 목록 |
| 채팅 | `st.chat_input`, `st.chat_message`로 질문·답변 |
| 근거 | 답변 아래 출처 (파일명, 쪽) |
| 작업 과정 | `st.expander("🔧 Agent 작업 과정")` 안에 `steps`를 순서대로 (Tool 이름, 입력, 결과 요약) |

상태 문구도 정해 둔다: 문서 없음 → "먼저 사이드바에서 문서를 등록해 주세요", 처리 중 → `st.spinner("문서를 분석하는 중...")`, 오류 → "잠시 후 다시 시도해 주세요".

실행: `streamlit run app.py`

### 2일 차 ⑤ 통합 실행 (1H)

**✅ 2일 차 끝 점검 (P0 게이트):** 화면에서 문서 등록 → 질문 → 요약 → 문제 출제를 한 번씩 성공하고, 매번 작업 과정이 보이면 MVP 완성. 안 되면 3일 차 처음 2시간은 이것부터 고친다. **이 게이트를 통과하기 전에는 P1(F-09, F-10)에 손대지 않는다.**

---

## 5. 3일 차 — 테스트 및 프로젝트 완성 (8H)

**3일 차 완료 목표 — 다른 사람이 GitHub 저장소를 내려받아 실행할 수 있는 상태로 완성한다.**

| 시간 | 수행 내용 | 산출물 |
| --- | --- | --- |
| 2H | 정상 및 예외 시나리오 테스트 | `tests/test_tools.py`, `docs/test_result.md` |
| 1H | 오류 수정 및 예외 처리 | 안정화된 코드 |
| 1H | Agent 응답 품질 개선 | 개선된 프롬프트·docstring |
| 1H | UI 개선 및 실행 과정 표시 | 최종 화면 |
| 1H | README.md 및 시스템 구성도 작성 | `README.md`, `docs/architecture.md` |
| 1H | 최종 확인 및 GitHub 정리 | 최종 저장소, `v1.0` 태그 |
| 1H | 여유 (밀린 일 처리) | — |

### 3일 차 ① 테스트 시나리오 (2H)

LLM 답은 매번 달라서 **"어떤 Tool이 불렸나", "형식이 맞나", "안내 문구가 나왔나"**를 확인한다.

| # | 종류 | 입력 | 기대 결과 | 확인 방법 |
| --- | --- | --- | --- | --- |
| T1 | 정상 | "JWT 인증 방식 설명해줘" | `search_docs` 호출, 근거 포함 답 | `steps[0]["tool"]`, 답에 "출처" |
| T2 | 정상 | "문서 요약해줘" | `summarize_docs` 호출 | `steps`에 이름 |
| T3 | 정상 | "객관식 문제 5개 내줘" | `make_quiz` 호출, 문제 5개 | 결과에서 문제 번호 개수 |
| T4 | 예외 | 문서에 없는 질문 "오늘 날씨 어때?" | "찾을 수 없습니다" | 답에 문구 포함 |
| T5 | 예외 | 문서 미등록 상태에서 질문 | 등록 안내 문구 | 빈 ChromaDB로 실행 |
| T6 | 예외 | 텍스트 없는 PDF(스캔본) | "텍스트를 추출할 수 없는 파일" | `rag.load_and_split()` 결과 |
| T7 | 예외 | 빈 질문 / 5,000자 질문 | 오류 없이 안내 | 예외가 나지 않음 |

- T5~T7은 LLM 없이도 테스트할 수 있게 만든다 (한도 절약).
- `pytest -v` 결과를 `docs/test_result.md`에 붙이고 **"확인한 것 / 확인 안 한 것"**을 같이 적는다.

### 3일 차 ② ~ ④ 수정·품질·UI (3H)

- 테스트에서 실패한 것 → 이슈처럼 `docs/test_result.md`에 적고 고친 뒤 다시 확인
- 근거가 엉뚱하면 `config.py`의 `CHUNK_SIZE`(500~1000)와 검색 개수 `k`(3~5)를 바꿔 본다
- **점심에 기능 동결:** 이후에는 버그 수정과 문서만 한다. 못 끝낸 P1은 뺀다 (미루지 않는다)

### 3일 차 ⑤ README와 구성도 (1H)

README 목차:

1. 프로젝트 소개 (한 문단 + 화면 캡처)
2. 주요 기능 (0.2 표)
3. 기술 스택 (0.1 표)
4. 시스템 구성도 (0.4 그림)
5. 설치 및 실행 방법 (`git clone` → 가상환경 → `pip install -r requirements.txt` → `.env` 작성 → `streamlit run app.py`)
6. 사용 방법 (캡처 3장: 등록, 질문, 문제 출제)
7. 테스트 결과 (`docs/test_result.md` 링크)
8. 한계와 개선 방향

### 3일 차 ⑥ 최종 확인 (1H)

> 발표·시연은 하지 않는다. 대신 처음 받는 사람 입장에서 실행과 테스트가 되는지 확인한다.

- **새 폴더에 저장소를 다시 받아서** README 순서대로 실행해 본다 (완료 목표 확인)
- 새 폴더에서 `pytest -v` 전체 실행, 결과를 `docs/test_result.md`와 비교
- 화면에서 문서 등록 → 질문(T1) → 요약(T2) → 문제 출제(T3) → 문서에 없는 질문(T4) → 작업 과정 펼쳐 보기를 한 번씩 직접 해 본다
- 마지막 커밋, `v1.0` 태그

### 3일 차 ⑦ 여유 (1H)

- 앞에서 밀린 일을 처리한다. 밀린 일이 없으면 `docs/test_result.md`의 "확인 안 한 것"을 줄인다
- 새 기능은 추가하지 않는다 (점심 기능 동결 유지)

---

## 6. Claude에게 요청하는 법

1. 이 문서의 칸 하나를 지정한다: "docs/GUIDE.md 1일 차 ⑤의 3번 칸 만들어줘. CLAUDE.md 규칙 따라서."
2. 코드를 받으면 **이해 안 되는 줄은 바로 질문**한다. 이해 못 한 코드는 커밋하지 않는다.
3. 표의 "확인 방법"대로 직접 실행해 본다.
4. 되면 커밋 `feat(F-0X): 설명`, 안 되면 오류 메시지 전체를 붙여서 다시 묻는다.
5. 명세와 다르게 만들었으면 `docs/SPEC.md`를 먼저 고친다.

## 7. 막히기 쉬운 곳

| 증상 | 먼저 볼 것 |
| --- | --- |
| Agent가 Tool을 안 부르거나 엉뚱한 걸 부름 | Tool docstring, 시스템 프롬프트의 Tool 선택 규칙 |
| 답이 문서와 다름 | LLM 없이 `rag.search()` 결과부터 확인 (검색이 틀리면 LLM 탓이 아님) |
| `429` 오류 | Gemini 무료 한도. 임베딩 재사용, 테스트 나눠 돌리기 |
| 예제 코드가 `ImportError` | 버전 차이. `pip show 패키지명`으로 버전 확인 후 Claude에게 그 버전 기준으로 요청 |
| 한국어 PDF 텍스트가 깨짐 | 1일 차에 샘플 PDF부터 확인, 안 되면 Markdown 교안 사용 |
| 1일 차 목표(콘솔에서 Tool 호출)를 못 맞춤 | 2일 차 오전까지 밀려도 괜찮다. 대신 P1을 전부 뺀다 |

## 8. 최종 제출 체크리스트 (공통 필수 조건)

- [ ] LLM API 연동 (Gemini)
- [ ] AI Agent 프레임워크 1개 이상 (LangChain)
- [ ] Agent가 선택·호출하는 Tool 1개 이상 (3개)
- [ ] 사용자 입력 및 결과 출력 UI (Streamlit)
- [ ] Agent 작업 진행 과정·도구 호출 내역 표시
- [ ] 정상 및 예외 테스트 5건 이상 (7건)
- [ ] GitHub에 소스 코드와 README 등록, `.env`는 올리지 않음
- [ ] 실행 프로그램, 테스트 결과 (`docs/test_result.md`)

## 9. 정한 것 (2026-12-16)

| 질문 | 결정 |
| --- | --- |
| 테스트에 쓸 교안 | 직접 만든 Markdown (`data/sample_lecture.md`) |
| P1 중 먼저 할 것 | F-10 문제 풀고 채점 (F-09는 그다음) |
| 발표·시연 | 하지 않음. 확인 테스트만 (3일 차 ⑥⑦은 최종 확인 1H + 여유 1H) |
| 일정 | 1일 차 2026-12-16 · 2일 차 12-17 · 3일 차 12-18, 하루 8시간 |
