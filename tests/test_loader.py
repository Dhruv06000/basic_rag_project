import pytest
from src.loader import load_documents


def test_loads_txt_files_with_metadata(tmp_path):
    (tmp_path / "a.txt").write_text("hello world", encoding="utf-8")

    docs = load_documents(tmp_path)

    assert len(docs) == 1
    assert docs[0]["content"] == "hello world"
    assert docs[0]["metadata"]["source"] == "a.txt"


def test_ignores_non_txt_files(tmp_path):
    (tmp_path / "a.txt").write_text("hello", encoding="utf-8")
    (tmp_path / "b.md").write_text("ignored", encoding="utf-8")

    docs = load_documents(tmp_path)

    assert len(docs) == 1
    assert docs[0]["metadata"]["source"] == "a.txt"


def test_results_sorted_by_filename(tmp_path):
    for name in ["b.txt", "c.txt", "a.txt"]:
        (tmp_path / name).write_text("some text", encoding="utf-8")

    docs = load_documents(tmp_path)

    assert [d["metadata"]["source"] for d in docs] == ["a.txt", "b.txt", "c.txt"]


def test_skips_empty_and_whitespace_files(tmp_path):
    (tmp_path / "good.txt").write_text("content", encoding="utf-8")
    (tmp_path / "empty.txt").write_text("", encoding="utf-8")
    (tmp_path / "blank.txt").write_text("   \n  ", encoding="utf-8")

    docs = load_documents(tmp_path)
    
    assert [d["metadata"]["source"] for d in docs] == ["good.txt"]


def test_skips_file_with_bad_encoding(tmp_path):
    (tmp_path / "good.txt").write_text("content", encoding="utf-8")
    (tmp_path / "bad.txt").write_bytes(b"\xff\xfe\x00bad")

    docs = load_documents(tmp_path)
    
    assert [d["metadata"]["source"] for d in docs] == ["good.txt"]


def test_missing_folder_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_documents(tmp_path / "does_not_exist")


def test_no_usable_documents_raises(tmp_path):
    (tmp_path / "empty.txt").write_text("", encoding="utf-8")

    with pytest.raises(ValueError):
        load_documents(tmp_path)