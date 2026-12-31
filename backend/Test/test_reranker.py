
from rag.reranker import EvidenceReranker


def test_exact_consolidated_revenue_statement_ranks_first():
    reranker = EvidenceReranker()

    query = (
        "Reliance Industries consolidated revenue "
        "from operations FY2024-25"
    )

    candidates = [
        {
            "page": 157,
            "score": 0.5793,
            "text": (
                "CONSOLIDATED FINANCIAL STATEMENTS "
                "Movement in Cash Flow Hedge "
                "Segment Revenue "
                "External Turnover 10,00,122 "
                "Inter Segment Turnover"
            ),
        },
        {
            "page": 127,
            "score": 0.5219,
            "text": (
                "CONSOLIDATED FINANCIAL STATEMENTS "
                "Consolidated Statement of Profit and Loss "
                "For the year ended 31st March, 2025 "
                "Revenue from Operations 9,80,136"
            ),
        },
        {
            "page": 85,
            "score": 0.5419,
            "text": (
                "STANDALONE FINANCIAL STATEMENTS "
                "Statement of Profit and Loss "
                "Revenue from Operations 5,32,792"
            ),
        },
    ]

    results = reranker.rerank(query, candidates, top_k=3)

    assert results[0]["page"] == 127


def test_ordinary_revenue_query_remains_supported():
    reranker = EvidenceReranker()

    results = reranker.rerank(
        query="revenue from operations",
        candidates=[
            {
                "page": 10,
                "score": 0.60,
                "text": "Revenue from Operations 100 crore",
            }
        ],
        top_k=1,
    )

    assert len(results) == 1
    assert results[0]["page"] == 10
