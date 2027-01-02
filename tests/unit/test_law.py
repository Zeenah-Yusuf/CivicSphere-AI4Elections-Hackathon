import numpy as np

from app.services.law_service import chunk_section, rank


def test_chunks_keep_section_heading_and_all_text():
    text = "\n".join(f"({i}) " + "word " * 50 for i in range(1, 6))
    chunks = chunk_section(130, "Offences on election day", text, max_words=120)
    assert len(chunks) == 3
    assert all(c.startswith("Section 130: Offences on election day.") for c in chunks)
    joined = " ".join(c.split(". ", 1)[1] for c in chunks)
    assert all(f"({i})" in joined for i in range(1, 6))


def test_short_section_is_one_chunk():
    assert chunk_section(156, "Citation", "This Act may be cited as the Electoral Act, 2026.") == [
        "Section 156: Citation. This Act may be cited as the Electoral Act, 2026."]


def test_rank_takes_best_chunk_per_section_over_both_queries():
    m = np.array([[1, 0, 0], [0, 1, 0], [0.2, 0.2, 0.9]], dtype=np.float32)
    chunks = [(1, "a"), (1, "b"), (2, "c")]
    q1, q2 = np.array([0.9, 0, 0.1], np.float32), np.array([0, 0.95, 0], np.float32)
    out = rank([q1, q2], m, chunks)
    assert out[0][0] == 1 and out[0][2] == "b" and round(out[0][1], 2) == 0.95
    assert out[1][0] == 2
