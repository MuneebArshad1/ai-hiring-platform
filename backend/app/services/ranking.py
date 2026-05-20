from typing import Any


def rank_candidates(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    sorted_results = sorted(
        results,
        key=lambda item: item.get("overall_score", 0),
        reverse=True,
    )

    return [
        {
            "rank": index + 1,
            "candidate": item.get("candidate"),
            "overall_score": item.get("overall_score", 0),
            "recommendation": item.get("recommendation", "Unknown"),
        }
        for index, item in enumerate(sorted_results)
    ]
