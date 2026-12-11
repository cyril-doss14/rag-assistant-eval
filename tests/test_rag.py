from src.chunk import split_doc
from src.retrieve import Retriever, rrf
from src.chunk import Chunk

DOC = """# Skilled Worker visa
## Your job
You must be paid at least £38,700 a year or the going rate for the job.
## Sponsorship
You need a certificate of sponsorship from a licensed employer.
"""


def test_split_keeps_headings():
    c = split_doc("sw", DOC)
    assert [x.heading for x in c] == ["Your job", "Sponsorship"] and c[0].id == "sw#0"


def test_long_sections_overlap():
    c = split_doc("x", "## H\n" + "word " * 600, max_chars=300, overlap=50)
    assert len(c) > 5 and all(len(x.text) <= 300 for x in c)


def test_rrf_rewards_agreement():
    assert rrf([[1, 2, 3], [2, 1, 3]])[:2] == [1, 2] or rrf([[1, 2, 3], [2, 1, 3]])[:2] == [2, 1]
    assert rrf([[5, 1], [1, 6]])[0] == 1


def test_bm25_retrieval_finds_salary():
    chunks = split_doc("sw", DOC) + [Chunk("other#0", "other", "Weather", "It rains a lot in Manchester.")]
    r = Retriever(chunks, embed_model=None)
    assert r.search("minimum salary paid", 1)[0].heading == "Your job"
