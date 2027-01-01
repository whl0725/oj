"""向量召回：用户向量与全部题目向量内积，取 TopK"""
from __future__ import annotations

import numpy as np


def recall_topk(
    user_vec: np.ndarray,
    problem_vecs: np.ndarray,
    k: int = 200,
) -> list[tuple[int, float]]:
    if user_vec is None or problem_vecs is None or len(problem_vecs) == 0:
        return []
    scores = problem_vecs @ user_vec
    k = min(int(k), len(scores))
    top_idx = np.argsort(-scores)[:k]
    return [(int(idx), float(scores[idx])) for idx in top_idx]


def score_all(
    user_vec: np.ndarray,
    problem_vecs: np.ndarray,
) -> list[tuple[int, float]]:
    """全量打分（当 Top200 过滤后候选不足时的兜底）"""
    if user_vec is None or problem_vecs is None or len(problem_vecs) == 0:
        return []
    scores = problem_vecs @ user_vec
    top_idx = np.argsort(-scores)
    return [(int(idx), float(scores[idx])) for idx in top_idx]
