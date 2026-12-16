# CLAUDE.md
- 기준 문서: docs/SPEC.md. 명세와 다르게 만들려면 먼저 명세를 고친다.
- 스택: Python, LangChain, Gemini(langchain-google-genai), ChromaDB, Streamlit, pytest. 버전은 requirements.txt 기준.
- 새 라이브러리 추가 전에 먼저 물어본다.
- 폴더 구조는 docs/GUIDE.md 2장을 따른다. 호출 방향: app → agent → tools → rag → config.
- API 키는 .env에서만 읽는다. 코드·커밋에 키를 쓰지 않는다.
- 한 번에 한 단계씩 만든다. 각 단계는 콘솔에서 확인할 수 있게 한다.
- 코드에는 짧은 한국어 주석을 단다. 나는 Agent 초보자라서 처음 나오는 개념은 짧게 설명해 준다.
- 내가 수정하거나 결정해야 할 일은 글로 묻지 말고 선택 카드(AskUserQuestion)로 보여준다. 추천안은 첫 번째에 "(추천)"을 붙인다.
- 작업이 하나 끝날 때마다 docs/devlog.md의 오늘 날짜 칸에 기록한다 (한 일·결정·문제와 해결·확인한 것·확인 안 한 것·다음 할 일).
