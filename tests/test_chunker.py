import pytest
from src.chunker import chunk_documents


def make_doc(n_words, source="doc.txt"):
    text = " ".join(f"w{i}" for i in range(n_words))
    return {"content": text, "metadata": {"source": source}}


def test_short_document_gives_one_chunk():
    chunks = chunk_documents([make_doc(50)], chunk_size=200, overlap=40)

    assert len(chunks) == 1
    assert chunks[0]["chunk_id"] == "chunk_001"
    assert chunks[0]["metadata"]["source"] == "doc.txt"


def test_chunks_have_exact_size_except_last():
    chunks = chunk_documents([make_doc(450)], chunk_size=200, overlap=40)

    sizes = [len(c["text"].split()) for c in chunks]
    assert sizes == [200, 200, 130]


def test_consecutive_chunks_share_exact_overlap():
    chunks = chunk_documents([make_doc(450)], chunk_size=200, overlap=40)

    for prev, nxt in zip(chunks, chunks[1:]):
        assert prev["text"].split()[-40:] == nxt["text"].split()[:40]


def test_no_tiny_trailing_chunk():
    # 360 words: chunks cover words 0-199 and 160-359, so a third chunk
    # would contain only words that are already in the second one
    chunks = chunk_documents([make_doc(360)], chunk_size=200, overlap=40)

    assert len(chunks) == 2


def test_each_chunk_keeps_its_own_source():
    docs = [make_doc(250, "a.txt"), make_doc(250, "b.txt")]

    chunks = chunk_documents(docs, chunk_size=200, overlap=40)

    assert [c["metadata"]["source"] for c in chunks] == ["a.txt", "a.txt", "b.txt", "b.txt"]


def test_chunk_ids_are_sequential_across_documents():
    docs = [make_doc(250, "a.txt"), make_doc(250, "b.txt")]

    chunks = chunk_documents(docs, chunk_size=200, overlap=40)

    assert [c["chunk_id"] for c in chunks] == [
        "chunk_001", "chunk_002", "chunk_003", "chunk_004"
    ]


def test_metadata_is_not_shared_between_chunks():
    chunks = chunk_documents([make_doc(250)], chunk_size=200, overlap=40)

    chunks[0]["metadata"]["source"] = "changed.txt"

    assert chunks[1]["metadata"]["source"] == "doc.txt"


@pytest.mark.parametrize(
    "chunk_size, overlap",
    [(0, 0), (-5, 0), (200, -1), (200, 200), (200, 250)],
)
def test_invalid_parameters_raise(chunk_size, overlap):
    with pytest.raises(ValueError):
        chunk_documents([make_doc(50)], chunk_size=chunk_size, overlap=overlap)