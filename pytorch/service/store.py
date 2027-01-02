"""服务数据加载：题目元信息、导出的向量、用户历史做题集合"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from utils import load_json, rating_to_level


class DataStore:
    def __init__(self, cfg: dict, root: Path):
        self.cfg = cfg
        self.root = root
        processed_dir = root / cfg["data"]["processed_dir"]
        # 自学习重新训练后会在 models/checkpoints/service_data 写入与模型向量一致的题目/交互元数据
        model_dir = root / "models" / "checkpoints"
        service_data_dir = model_dir / "service_data"
        data_dir = (
            service_data_dir
            if (service_data_dir / "problems.csv").exists()
            else processed_dir
        )
        problems_path = data_dir / "problems.csv"
        problem_vec_path = root / cfg["model"]["problem_vec"]
        user_vec_path = root / cfg["model"]["user_vec"]
        interactions_path = data_dir / "interactions.csv"

        self.available = True
        self.error = ""
        if not problems_path.exists() or not problem_vec_path.exists() or not user_vec_path.exists():
            self.available = False
            self.error = (
                "缺少推荐模型产物，请先依次运行 pipelines/01~06 完成数据准备、训练与向量导出"
            )
            self.problems: dict[int, dict] = {}
            self.problem_vecs = np.zeros((0, 1), dtype=np.float32)
            self.user_vecs = np.zeros((0, 1), dtype=np.float32)
            self.user_map: dict[str, int] = {}
            self.done_by_user: dict[int, set[int]] = {}
            self.popular_ids: list[int] = []
            self.n_problems = 0
            self.n_users = 0
            return

        problems_df = pd.read_csv(problems_path).sort_values("problem_id")
        self.problem_vecs = np.load(problem_vec_path).astype(np.float32)
        self.user_vecs = np.load(user_vec_path).astype(np.float32)
        self.n_problems = len(problems_df)
        self.n_users = len(self.user_vecs)

        self.problems = {}
        for row in problems_df.itertuples(index=False):
            tags = [t.strip() for t in str(row.tags or "").split(",") if t.strip()]
            self.problems[int(row.problem_id)] = {
                "problem_id": int(row.problem_id),
                "contest_id": int(row.contest_id),
                "index": str(row.index),
                "title": str(row.title),
                "rating": int(row.rating),
                "tags": tags,
                "difficulty": rating_to_level(int(row.rating)),
            }

        self.user_map = load_json(data_dir / "user_map.json", default={}) or {}
        # 兼容 user_map 的 key 为字符串
        self.user_map = {str(k): int(v) for k, v in self.user_map.items()}

        self.done_by_user: dict[int, set[int]] = {}
        self.popular_ids: list[int] = []
        if interactions_path.exists():
            interactions = pd.read_csv(interactions_path)
            for row in interactions[["user_id", "problem_id"]].itertuples(index=False):
                self.done_by_user.setdefault(int(row.user_id), set()).add(int(row.problem_id))
            ac_only = interactions[interactions["verdict"] == "OK"]
            counts = ac_only["problem_id"].value_counts()
            popular = [int(pid) for pid in counts.index.tolist()]
            seen_popular = set(popular)
            popular.extend(pid for pid in self.problems if pid not in seen_popular)
            self.popular_ids = popular

    def resolve_user(self, raw_user_id) -> int | None:
        """外部 user_id 可以是模型内的整数 id，也可以是 user_map 中的 handle"""
        if raw_user_id is None:
            return None
        text = str(raw_user_id).strip()
        if not text:
            return None
        if text in self.user_map:
            return self.user_map[text]
        try:
            uid = int(text)
        except (TypeError, ValueError):
            return None
        if 0 <= uid < self.n_users:
            return uid
        return None

    def get_user_vector(self, uid: int | None) -> np.ndarray | None:
        if uid is None or uid < 0 or uid >= len(self.user_vecs):
            return None
        return self.user_vecs[uid]

    def mean_problem_vector(self, problem_ids) -> np.ndarray | None:
        vectors = []
        for pid in problem_ids:
            if 0 <= int(pid) < len(self.problem_vecs):
                vectors.append(self.problem_vecs[int(pid)])
        if not vectors:
            return None
        mean = np.mean(np.vstack(vectors), axis=0)
        norm = float(np.linalg.norm(mean))
        if norm > 0:
            mean = mean / norm
        return mean.astype(np.float32)

    def tag_profile_vector(self, tags: list[str]) -> np.ndarray | None:
        normalized = {str(t).strip().lower() for t in tags if str(t).strip()}
        if not normalized:
            return None
        matched_ids = [
            pid
            for pid, meta in self.problems.items()
            if any(tag.lower() in normalized for tag in meta["tags"])
        ]
        return self.mean_problem_vector(matched_ids)
