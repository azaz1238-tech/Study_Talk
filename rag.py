"""문서 처리: 읽기 → 조각 나누기 → 임베딩 → ChromaDB 저장 → 검색.

💡 RAG(Retrieval-Augmented Generation): 질문과 관련된 문서 조각을 먼저 찾아서(검색)
   LLM에게 함께 건네 답을 만들게 하는 방식. 이 파일은 그중 "찾기"를 맡는다.

호출 방향: rag.py는 config.py만 부른다 (agent·tools·app을 import하지 않는다).
"""

import hashlib
from functools import lru_cache
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

import config

SUPPORTED = {".pdf", ".md"}
COLLECTION = "lecture"  # ChromaDB 컬렉션 이름 (SPEC §5). 💡 컬렉션 = DB 안의 표 하나


class DocumentError(ValueError):
    """사용자에게 그대로 보여줄 안내 문구를 담은 오류 (문구는 SPEC §6.3)."""


def file_hash(path: str | Path) -> str:
    """파일 내용의 해시(sha256 앞 16자). 이름이 같아도 내용이 다르면 값이 달라진다."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def load_and_split(path: str | Path, name: str | None = None) -> list[Document]:
    """PDF·MD 파일을 읽어 조각(Document) 목록으로 나눈다.

    name: 출처로 보여줄 파일명. Streamlit 업로드처럼 임시 파일로 저장해 넘길 때
          원래 파일명을 주려고 쓴다. 없으면 path의 파일명.
    조각 메타데이터: source(파일명), page(PDF만, 1부터), file_hash
    """
    path = Path(path)
    name = name or path.name
    ext = path.suffix.lower()
    if ext not in SUPPORTED:
        raise DocumentError(f"PDF 또는 Markdown 파일만 등록할 수 있습니다: {name}")

    # 1) 읽기. 💡 Document = 글(page_content) + 꼬리표(metadata)를 묶은 LangChain 객체
    if ext == ".pdf":
        # 쪽마다 Document 1개. 쪽 번호는 1부터
        pages = [
            Document(page_content=p.extract_text() or "", metadata={"page": i})
            for i, p in enumerate(PdfReader(path).pages, start=1)
        ]
    else:
        # MD는 파일 전체가 Document 1개. 쪽이 없다 (출처에는 '-'로 표시)
        pages = [Document(page_content=path.read_text(encoding="utf-8"), metadata={})]

    # 글자가 하나도 없으면 (스캔본 PDF, 빈 파일) 등록하지 않는다
    if not any(d.page_content.strip() for d in pages):
        raise DocumentError(f"텍스트를 추출할 수 없는 파일입니다: {name}")

    # 2) 조각 나누기. 문단 → 줄 → 문장 → 글자 순으로 자연스러운 경계를 찾아 자른다
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP
    )
    chunks = splitter.split_documents(pages)  # 쪽 메타데이터는 조각에 그대로 복사된다

    # 3) 모든 조각에 출처와 해시를 붙인다
    h = file_hash(path)
    for c in chunks:
        c.metadata.update({"source": name, "file_hash": h})
    return [c for c in chunks if c.page_content.strip()]


@lru_cache(maxsize=1)  # 처음 한 번만 만들고 이후에는 같은 객체를 재사용
def get_store() -> Chroma:
    """ChromaDB 저장소. 💡 임베딩 = 글을 숫자 목록(벡터)으로 바꾼 것.
    뜻이 비슷한 글은 벡터도 가까워서, 질문과 가까운 조각을 찾을 수 있다."""
    emb = GoogleGenerativeAIEmbeddings(model=config.EMBED_MODEL)
    return Chroma(
        collection_name=COLLECTION,
        embedding_function=emb,
        persist_directory=config.CHROMA_DIR,  # 디스크에 저장 → 앱을 다시 켜도 남아 있음
    )


def is_registered(h: str) -> bool:
    """이 해시의 문서가 이미 저장되어 있나? (임베딩 API를 부르지 않는다)"""
    return bool(get_store().get(where={"file_hash": h}, limit=1)["ids"])


def list_docs() -> list[str]:
    """등록된 문서의 파일명 목록 (등록 순서대로, 중복 없이)."""
    metas = get_store().get(include=["metadatas"])["metadatas"]
    return list(dict.fromkeys(m["source"] for m in metas))


def has_docs() -> bool:
    """문서가 하나라도 있나? (agent.ask()의 사전 검사용, LLM·임베딩 호출 없음)"""
    return bool(get_store().get(limit=1)["ids"])


def build_index(path: str | Path, name: str | None = None) -> dict:
    """파일 하나를 읽어 임베딩하고 저장한다.

    반환: {"status": "added", "source": 파일명, "chunks": 조각 수}
          {"status": "duplicate", "source": 파일명}  ← 같은 내용이 이미 있으면 임베딩 생략
    """
    name = name or Path(path).name
    h = file_hash(path)
    if is_registered(h):
        return {"status": "duplicate", "source": name}

    chunks = load_and_split(path, name)
    store = get_store()
    try:
        # id를 "해시-번호"로 정해 두면 같은 조각이 두 번 들어가지 않는다
        store.add_documents(chunks, ids=[f"{h}-{i}" for i in range(len(chunks))])
    except Exception as e:
        # 임베딩 API 오류(429 등)로 중간에 멈추면, 일부만 들어간 조각을 지운다 (SPEC F-02)
        store.delete(where={"file_hash": h})
        raise DocumentError("잠시 후 다시 시도해 주세요") from e
    return {"status": "added", "source": name, "chunks": len(chunks)}


def search(query: str, k: int = config.SEARCH_K) -> list[Document]:
    """질문과 뜻이 가까운 조각 k개를 찾는다 (LLM 없이 검색만, 임베딩 1번 호출).

    문서가 없으면 빈 목록. 💡 벡터 검색은 '가장 가까운 것'을 항상 돌려주므로,
    문서와 상관없는 질문에도 조각이 나온다. 상관없음 판단은 LLM(시스템 프롬프트)이 한다.
    """
    if not has_docs():
        return []
    return get_store().similarity_search(query, k=k)


if __name__ == "__main__":
    # 콘솔 확인용: python rag.py
    import sys

    sys.stdout.reconfigure(encoding="utf-8")  # 윈도우 콘솔 한국어 깨짐 방지

    sample = config.BASE_DIR / "data" / "sample_lecture.md"
    chunks = load_and_split(sample)
    print(f"[3단계] {sample.name} → 조각 {len(chunks)}개")
    print("첫 조각 메타데이터:", chunks[0].metadata)
    print("첫 조각 내용 (앞 200자):")
    print(chunks[0].page_content[:200])

    print("\n[4단계] 임베딩 → ChromaDB 저장")
    print("1번째 등록:", build_index(sample))
    print("2번째 등록:", build_index(sample), "← 임베딩 생략")
    print("저장된 조각 수:", get_store()._collection.count(), "| 등록 목록:", list_docs())

    print("\n[5단계] 검색 (LLM 없이)")
    for q in ["JWT 구조", "오늘 날씨 어때?"]:
        print(f"질문: {q}")
        # 점수 = 거리. 작을수록 질문과 가깝다
        for d, score in get_store().similarity_search_with_score(q, k=config.SEARCH_K):
            first = d.page_content.strip().splitlines()[0][:40]
            print(f"  거리 {score:.3f} | {d.metadata['source']} p.{d.metadata.get('page', '-')} | {first}")
