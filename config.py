"""환경 설정 모음. 값의 기준은 docs/SPEC.md §5.

다른 파일은 여기 값을 `import config` 후 `config.CHUNK_SIZE`처럼 읽는다.
config.py는 프로젝트의 다른 파일을 부르지 않는다 (호출 방향의 맨 아래).
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# 프로젝트 폴더 = 이 파일이 있는 폴더. 어느 위치에서 실행해도 경로가 같게 하려고 쓴다.
BASE_DIR = Path(__file__).resolve().parent

# .env 파일의 내용을 환경 변수(os.environ)로 불러온다.
# 💡 환경 변수: 프로그램 밖(OS)에 저장된 값. 키를 코드에 직접 쓰지 않으려고 쓴다.
#    langchain-google-genai는 GOOGLE_API_KEY 환경 변수를 알아서 읽는다.
load_dotenv(BASE_DIR / ".env")

# ── API 키 ─────────────────────────────────────────
# 키가 없어도 여기서는 오류를 내지 않는다.
# (LLM 없이 도는 테스트 T5~T7이 키 없이도 import할 수 있게 하려고)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# ── 모델 ───────────────────────────────────────────
LLM_MODEL = "gemini-3.5-flash-lite"           # 답변 생성, Tool 선택
EMBED_MODEL = "models/gemini-embedding-001"   # 글 → 숫자 벡터

# ── 문서 나누기·검색 ───────────────────────────────
# 💡 조각(chunk): 긴 문서를 검색하기 좋게 자른 한 덩어리.
#    겹침(overlap)은 조각 경계에서 문장이 잘려 뜻이 끊기지 않게 앞 조각 끝을 조금 다시 넣는 것.
CHUNK_SIZE = 800       # 조각 하나의 최대 글자 수 (조정 범위 500~1000)
CHUNK_OVERLAP = 100    # 조각끼리 겹치는 글자 수
SEARCH_K = 4           # 검색할 때 가져올 조각 개수 (조정 범위 3~5)

# ── 저장 위치 ──────────────────────────────────────
CHROMA_DIR = str(BASE_DIR / "chroma_db")          # 벡터 DB 저장 폴더 (.gitignore)
PROMPT_PATH = BASE_DIR / "prompts" / "system_prompt.txt"

# ── 입력 제한 ──────────────────────────────────────
MAX_QUESTION_CHARS = 1000   # 질문 최대 글자 수
MAX_DOCS = 3                # 등록할 수 있는 문서 최대 개수


if __name__ == "__main__":
    # 콘솔 확인용: python config.py
    import sys

    # 윈도우 콘솔(cp949)에서 한국어 출력이 깨지지 않게 UTF-8로 바꾼다
    sys.stdout.reconfigure(encoding="utf-8")

    if GOOGLE_API_KEY:
        # 키 전체는 절대 출력하지 않는다. 앞 4글자만.
        print(f"API 키: 읽음 (앞 4글자 {GOOGLE_API_KEY[:4]}, 길이 {len(GOOGLE_API_KEY)})")
    else:
        print("API 키: 없음 → .env에 GOOGLE_API_KEY=... 를 적어 주세요")

    print(f"LLM 모델: {LLM_MODEL}")
    print(f"임베딩 모델: {EMBED_MODEL}")
    print(f"조각 크기/겹침: {CHUNK_SIZE} / {CHUNK_OVERLAP}, 검색 개수 k: {SEARCH_K}")
    print(f"질문 최대: {MAX_QUESTION_CHARS}자, 문서 최대: {MAX_DOCS}개")
    print(f"ChromaDB 폴더: {CHROMA_DIR}")
    print(f"프롬프트 파일: {PROMPT_PATH} (있음: {PROMPT_PATH.exists()})")
