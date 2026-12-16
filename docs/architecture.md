# 시스템 구성도 (architecture)

> 스터디톡이 어떤 파일로 나뉘고, 문서 등록과 질문이 어떤 순서로 처리되는지 정리한 문서다.
> 기능과 값(조각 크기, 모델 이름, 안내 문구)의 기준은 [SPEC.md](SPEC.md)다. 이 문서는 값을 다시 적지 않고 SPEC을 가리킨다.

---

## 1. 한눈에 보기

파일 5개가 층으로 나뉜다. 위에서 아래로만 부른다.

```mermaid
flowchart TD
    U(["학습자"]) --> APP

    subgraph 코드
        APP["app.py<br/>화면 (Streamlit)"]
        AGENT["agent.py<br/>Agent: Tool 고르기, 호출 내역 정리"]
        TOOLS["tools.py<br/>Tool 3개: search_docs · summarize_docs · make_quiz"]
        RAG["rag.py<br/>문서 읽기 · 나누기 · 임베딩 · 저장 · 검색"]
        CONFIG["config.py<br/>설정값 · API 키 읽기"]
    end

    APP -->|질문| AGENT
    APP -.->|문서 등록| RAG
    AGENT -->|Tool 호출| TOOLS
    AGENT -.->|문서 수 확인| RAG
    TOOLS -->|조각 검색| RAG
    RAG --> CONFIG

    PROMPT[/"prompts/system_prompt.txt"/] --> AGENT
    ENV[/".env (GOOGLE_API_KEY)"/] --> CONFIG
    RAG <--> DB[("ChromaDB<br/>chroma_db/")]
    AGENT <--> GEM{{"Gemini API<br/>LLM · 임베딩"}}
    TOOLS <--> GEM
    RAG <--> GEM
```

- 실선: 기본 호출 경로 (한 칸씩)
- 점선: 중간 층을 건너뛰는 호출 (아래 2장 규칙에 따라 허용)
- `config.py`는 모든 파일이 읽는다. 그림에서는 `rag.py` 쪽만 그렸다.

---

## 2. 호출 규칙

**아래쪽 파일은 위쪽 파일을 부르지(import하지) 않는다.**

순서: `app.py` → `agent.py` → `tools.py` → `rag.py` → `config.py`

| 호출 | 허용 | 이유 |
| --- | --- | --- |
| 위 → 바로 아래 (예: `tools.py` → `rag.py`) | ✅ | 기본 경로 |
| 위 → 두 칸 이상 아래 (예: `app.py` → `rag.py`) | ✅ | 전달만 하는 함수를 만들지 않기 위해 |
| 아래 → 위 (예: `rag.py` → `agent.py`) | ❌ | 순환 import가 생기고, 아래 파일을 혼자 테스트할 수 없게 됨 |

건너뛰는 호출은 지금 두 곳뿐이다.

- **문서 등록:** `app.py` → `rag.py`. 등록은 판단이 필요 없는 정해진 작업이라 LLM(Agent)을 거치지 않는다.
- **문서 미등록 검사:** `agent.py` → `rag.py`. `agent.ask()`가 LLM을 부르기 전에 문서가 있는지 확인한다 (한도 절약, 테스트 T5).

> 💡 **왜 이 규칙이 중요한가:** `rag.py`가 `agent.py`를 모르면, `rag.py`는 Gemini LLM이나 Streamlit 없이도 콘솔에서 혼자 실행하고 테스트할 수 있다. 문제가 생겼을 때 "검색이 틀렸나, LLM이 틀렸나"를 나눠서 볼 수 있다.

---

## 3. 처리 흐름

### 3.1 문서 등록 (F-01, F-02)

```mermaid
sequenceDiagram
    actor 학습자
    participant app as app.py
    participant rag as rag.py
    participant gem as Gemini 임베딩
    participant db as ChromaDB

    학습자->>app: 파일 업로드 + "문서 등록"
    app->>app: 개수 검사 (최대 개수는 SPEC §5)
    app->>rag: 파일 전달
    rag->>rag: 파일 내용 해시 계산
    rag->>db: 같은 해시가 있나?
    alt 이미 있음
        rag-->>app: "이미 등록된 문서입니다"
    else 처음
        rag->>rag: 읽기 → 조각 나누기 (텍스트 없으면 중단)
        rag->>gem: 조각 임베딩
        gem-->>rag: 벡터
        rag->>db: 조각 + 벡터 + 메타데이터(source, page, file_hash) 저장
        rag-->>app: 등록 완료
    end
    app-->>학습자: 사이드바 목록 갱신
```

- 임베딩은 등록할 때 한 번만 한다. 앱을 다시 켜도 `chroma_db/`의 벡터를 그대로 쓴다 (무료 한도 절약).
- 임베딩 중 오류가 나면 일부만 저장된 조각을 남기지 않는다 (SPEC §3 F-02).

### 3.2 질문 처리 (F-03 ~ F-08)

```mermaid
sequenceDiagram
    actor 학습자
    participant app as app.py
    participant agent as agent.py
    participant llm as Gemini LLM
    participant tools as tools.py
    participant rag as rag.py

    학습자->>app: 질문 입력
    app->>agent: ask(question)
    agent->>agent: 사전 검사 (빈 질문 · 길이 초과)
    agent->>rag: 문서가 있나?
    alt 검사 실패
        agent-->>app: 안내 문구 (LLM 호출 없음)
    else 통과
        agent->>llm: 질문 + 시스템 프롬프트 + Tool 목록
        llm-->>agent: "search_docs를 이 입력으로 불러라"
        agent->>tools: search_docs(query)
        tools->>rag: 관련 조각 k개 검색
        rag-->>tools: 조각 + 출처
        tools-->>agent: 조각 + [출처: 파일명 p.쪽]
        agent->>llm: Tool 결과 전달
        llm-->>agent: 최종 답 (근거 포함)
        agent-->>app: answer(최종 답) + steps(호출 내역)
    end
    app-->>학습자: 답변 + 출처 + 🔧 Agent 작업 과정
```

- 위 그림은 `search_docs` 예시다. `summarize_docs`와 `make_quiz`는 Tool 안에서 Gemini LLM을 한 번 더 불러 요약문·문제를 만든다.
- 검색할 때도 질문 문장을 임베딩해야 하므로 `rag.py`가 Gemini 임베딩을 한 번 부른다.
- Tool이 "관련 내용을 찾지 못했습니다."를 돌려주면 Agent는 "업로드한 문서에서 찾을 수 없습니다"라고 답한다 (시스템 프롬프트 규칙).

> 💡 **Agent의 핵심은 두 번째 LLM 호출 전후다.** LLM이 직접 문서를 읽는 것이 아니라, "어떤 Tool을 어떤 입력으로 부를지"만 정하고 실제 실행은 우리 코드가 한다. 그 결과를 다시 LLM에게 주면 LLM이 답을 쓴다.

---

## 4. 파일별 역할

| 파일 | 하는 일 | 부르는 것 | 관련 기능 | 혼자 확인하는 방법 |
| --- | --- | --- | --- | --- |
| `app.py` | 화면 4구역(사이드바·채팅·근거·작업 과정), 업로드 개수 검사, 상태 문구 | `agent`, `rag` | F-01, F-06, F-08, F-10 | `streamlit run app.py` |
| `agent.py` | 시스템 프롬프트를 읽어 Agent 생성, 사전 검사, `ask()`가 최종 답과 `steps`를 나눠 반환 | `tools`, `rag`, `config` | F-07, F-08, F-09 | `python agent.py` → Tool 호출과 답 출력 |
| `tools.py` | `search_docs`, `summarize_docs`, `make_quiz`. docstring이 Agent의 Tool 선택 기준 | `rag`, `config` | F-03, F-04, F-05, F-06 | 함수를 직접 불러 결과 형식 확인 |
| `rag.py` | 파일 읽기(PDF·MD), 조각 나누기, 해시로 중복 검사, 임베딩, ChromaDB 저장·검색, 문서 목록 | `config` | F-01, F-02 | `python rag.py` → 조각 개수, "JWT" 검색 결과 |
| `config.py` | `.env`에서 API 키 읽기, 모델 이름·조각 크기·k·최대 길이·경로 | (없음) | 전체 | `python config.py` → 키 앞 4글자 |
| `prompts/system_prompt.txt` | Agent 역할, Tool 선택 규칙, "문서에 없으면 지어내지 않기" | — | F-07 | Agent 답변으로 확인 |
| `tests/test_tools.py` | 테스트 T1~T7 | 위 파일들 | 전체 | `pytest -v` |

- `agent.ask()` 반환 형식, Tool 입력·출력은 [SPEC.md §4](SPEC.md#4-tool-명세)를 따른다.
- 안내 문구는 [SPEC.md §6.3](SPEC.md#63-안내-문구-코드테스트에서-이-문구를-그대로-쓴다) 문구를 그대로 쓴다.

---

## 5. 데이터와 외부 서비스

| 대상 | 무엇 | 누가 쓰나 |
| --- | --- | --- |
| ChromaDB (`chroma_db/`) | 조각 + 벡터 + 메타데이터. 컬렉션 하나. `.gitignore`로 저장소에서 제외 | `rag.py`만 |
| Gemini 임베딩 | 문서 등록 시 조각마다, 검색 시 질문마다 1번 | `rag.py`만 |
| Gemini LLM | Tool 고르기와 최종 답, 요약문·문제 만들기 | `agent.py`, `tools.py` |
| `.env` | `GOOGLE_API_KEY`. 저장소에는 `.env.example`만 | `config.py`만 |

컬렉션 이름, 모델 이름, 조각 크기 같은 값은 [SPEC.md §5](SPEC.md#5-데이터)에 있다.

**질문 한 번에 드는 Gemini 호출 (무료 한도 계산용):**

| 질문 종류 | LLM | 임베딩 |
| --- | --- | --- |
| 사전 검사에서 막힘 | 0 | 0 |
| `search_docs` | 2 (Tool 고르기, 답 쓰기) | 1 |
| `summarize_docs` · `make_quiz` | 3 (Tool 고르기, Tool 안에서 생성, 답 쓰기) | 0~1 (주제가 있으면 1) |
