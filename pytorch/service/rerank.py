"""三道防线：过滤已做、跨页去重、MMR 打散 + 标签配额 + 难度阶梯 + 探索流量"""
from __future__ import annotations

import random

import numpy as np


def build_user_tag_stats(problem_ids, problems: dict[int, dict]) -> dict[str, int]:
    stats: dict[str, int] = {}
    for pid in problem_ids:
        meta = problems.get(int(pid))
        if not meta:
            continue
        for tag in meta["tags"]:
            stats[tag] = stats.get(tag, 0) + 1
    return stats


def build_reason(
    pid: int,
    problems: dict[int, dict],
    user_tag_stats: dict[str, int],
    is_explore: bool = False,
    ability_rating: float | None = None,
) -> str:
    if is_explore:
        return "探索新题型，拓展做题视野"
    meta = problems.get(pid) or {}
    tags = meta.get("tags") or []
    if user_tag_stats and tags:
        matched = max(tags, key=lambda t: user_tag_stats.get(t, 0))
        if user_tag_stats.get(matched, 0) > 0:
            return f"因为你擅长 {matched}"
    rating = meta.get("rating")
    if ability_rating and rating:
        return f"难度 {rating} 适合你当前水平"
    return "根据你的做题偏好推荐"


def rerank(
    user_vec: np.ndarray | None,
    candidates: list[tuple[int, float]],
    problem_vecs: np.ndarray,
    problems: dict[int, dict],
    done_ids: set[int],
    seen_ids: set[int],
    size: int,
    service_cfg: dict,
    rng: random.Random,
) -> list[tuple[int, bool]]:
    """返回 [(problem_id, is_explore), ...]"""
    done_ids = {int(x) for x in done_ids}
    seen_ids = {int(x) for x in seen_ids}
    filtered = [
        (int(pid), float(score))
        for pid, score in candidates
        if int(pid) not in done_ids
        and int(pid) not in seen_ids
        and int(pid) in problems
    ]
    if not filtered or size <= 0:
        return []

    lam = float(service_cfg.get("mmr_lambda", 0.7))
    quota_ratio = float(service_cfg.get("tag_quota_ratio", 0.3))
    explore_ratio = float(service_cfg.get("explore_ratio", 0.15))
    max_per_tag = max(1, int(size * quota_ratio))

    # 难度阶梯：用已做题目平均难度近似用户能力值，优先能力值 +100~+300 区间
    done_ratings = [
        problems[pid]["rating"] for pid in done_ids if pid in problems
    ]
    ability_rating = float(np.mean(done_ratings)) if done_ratings else None

    def adjusted_relevance(pid: int, base_score: float) -> float:
        relevance = base_score
        if ability_rating is not None:
            rating = problems[pid]["rating"]
            if ability_rating + 100 <= rating <= ability_rating + 300:
                relevance += 0.08
            elif rating < ability_rating - 200:
                relevance -= 0.05
        return relevance

    # 预计算候选集内部相似度矩阵，避免 MMR 循环里反复做逐对向量内积
    filtered_ids = [pid for pid, _ in filtered]
    filtered_vecs = problem_vecs[filtered_ids]
    similarity_matrix = filtered_vecs @ filtered_vecs.T
    similarity_pos = {pid: idx for idx, pid in enumerate(filtered_ids)}

    # MMR + 标签配额
    selected: list[int] = []
    selected_positions: list[int] = []
    tag_counts: dict[str, int] = {}
    remaining = list(filtered)
    while len(selected) < size and remaining:
        best_pid = None
        best_score = -1e18
        best_idx = -1
        for idx, (pid, base_score) in enumerate(remaining):
            tags = problems[pid]["tags"]
            if tags and all(tag_counts.get(tag, 0) >= max_per_tag for tag in tags):
                continue
            relevance = adjusted_relevance(pid, base_score)
            row = similarity_pos[pid]
            redundancy = max(
                (float(similarity_matrix[row, pos]) for pos in selected_positions),
                default=0.0,
            )
            score = lam * relevance - (1.0 - lam) * redundancy
            if score > best_score:
                best_score = score
                best_pid = pid
                best_idx = idx
        if best_pid is None:
            break
        selected.append(best_pid)
        selected_positions.append(similarity_pos[best_pid])
        for tag in problems[best_pid]["tags"]:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
        remaining.pop(best_idx)

    # 探索流量：用候选池中未选中的题随机替换尾部，按 8:2 混排
    result_ids: list[int] = []
    explore_ids: list[int] = []
    if size >= 4:
        n_explore = max(1, int(round(size * explore_ratio)))
        explore_pool = [
            pid for pid, _ in remaining if pid not in selected and pid not in seen_ids
        ]
        # 候选不足时从题库中其他未做/未推题目补充
        if len(explore_pool) < n_explore:
            extra = [
                pid
                for pid in problems
                if pid not in done_ids
                and pid not in seen_ids
                and pid not in selected
                and pid not in explore_pool
            ]
            rng.shuffle(extra)
            explore_pool.extend(extra)
        if explore_pool:
            explore_ids = rng.sample(explore_pool, min(n_explore, len(explore_pool)))
        main_count = max(0, size - len(explore_ids))
        main_selected = selected[:main_count]
        result_ids = list(main_selected)
        # 均匀插入探索题，避免连续同类
        for offset, eid in enumerate(explore_ids, start=1):
            insert_pos = min(len(result_ids), (offset * size) // (len(explore_ids) + 1))
            result_ids.insert(insert_pos, eid)
    else:
        result_ids = list(selected[:size])

    # 候选仍不足 size 时用剩余未选候选补齐
    if len(result_ids) < size:
        for pid, _ in remaining:
            if pid not in result_ids and pid not in explore_ids:
                result_ids.append(pid)
            if len(result_ids) >= size:
                break

    explore_set = set(explore_ids)
    return [(pid, pid in explore_set) for pid in result_ids[:size]]
