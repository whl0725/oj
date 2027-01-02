"""阶段二：生成题目特征与正负样本

产物：
  data/processed/problem_text_vec.npy  (N, 512)
  data/processed/problem_tags.npy      (N, n_tags)
  data/processed/problem_diff.npy      (N,)
  data/processed/tag_names.json
  data/samples/train.csv               (user_id, pos_problem_id, neg_problem_id)
  data/samples/test.csv                (user_id, held_out_problem_ids)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils import load_config, rating_to_diff, save_json  # noqa: E402


def encode_texts(
    texts: list[str],
    dim: int = 512,
    use_sentence_transformer: bool = False,
    model_name: str = "BAAI/bge-small-zh-v1.5",
) -> np.ndarray:
    """题干向量：优先使用 sentence-transformers，不可用时回退到本地哈希向量"""
    if use_sentence_transformer:
        try:
            from sentence_transformers import SentenceTransformer

            print(f"[04] 使用 {model_name} 编码题干 ...")
            model = SentenceTransformer(model_name)
            vectors = model.encode(
                texts,
                batch_size=32,
                show_progress_bar=True,
                normalize_embeddings=True,
            )
            return np.asarray(vectors, dtype=np.float32)
        except Exception as exc:
            print(f"[04] sentence-transformers 不可用，回退到本地哈希向量: {exc}")

    vectors = np.zeros((len(texts), dim), dtype=np.float32)
    for row_idx, text in enumerate(texts):
        tokens = re.findall(r"[A-Za-z0-9_]+|[\u4e00-\u9fff]", str(text).lower())
        if not tokens:
            tokens = [str(row_idx)]
        for token in tokens:
            digest = int(hashlib.md5(token.encode("utf-8")).hexdigest()[:8], 16)
            col = digest % dim
            sign = 1.0 if ((digest >> 31) & 1) else -1.0
            vectors[row_idx, col] += sign
        norm = float(np.linalg.norm(vectors[row_idx]))
        if norm > 0:
            vectors[row_idx] /= norm
    return vectors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--neg", type=int, default=None, help="每个正样本配多少负样本")
    parser.add_argument("--processed-dir", default=None)
    parser.add_argument("--samples-dir", default=None)
    args = parser.parse_args()

    cfg = load_config()
    processed_dir = Path(args.processed_dir) if args.processed_dir else ROOT / cfg["data"]["processed_dir"]
    if not processed_dir.is_absolute():
        processed_dir = ROOT / processed_dir
    samples_dir = Path(args.samples_dir) if args.samples_dir else ROOT / cfg["data"]["samples_dir"]
    if not samples_dir.is_absolute():
        samples_dir = ROOT / samples_dir
    samples_dir.mkdir(parents=True, exist_ok=True)

    problems = pd.read_csv(processed_dir / "problems.csv").sort_values("problem_id").reset_index(drop=True)
    interactions = pd.read_csv(processed_dir / "interactions.csv").sort_values("timestamp").reset_index(drop=True)

    # 1. 题目特征
    problem_ids = problems["problem_id"].astype(int).tolist()
    if problem_ids != list(range(len(problems))):
        raise ValueError("problem_id 需为 0..N-1 连续编号，请重新执行 02_build_problems.py")

    vector_dim = int(cfg["features"]["vec_dim"])
    text_vectors = encode_texts(
        problems["description"].fillna("").astype(str).tolist(),
        dim=vector_dim,
        use_sentence_transformer=bool(cfg["features"].get("use_sentence_transformer", False)),
        model_name=str(cfg["features"].get("sentence_model", "BAAI/bge-small-zh-v1.5")),
    )

    tag_lists = []
    tag_set = set()
    for value in problems["tags"].fillna(""):
        tags = [t.strip() for t in str(value).split(",") if t.strip()]
        tag_lists.append(tags)
        tag_set.update(tags)
    tag_names = sorted(tag_set)
    tag_to_idx = {tag: i for i, tag in enumerate(tag_names)}
    tag_matrix = np.zeros((len(problems), len(tag_names)), dtype=np.float32)
    for row_idx, tags in enumerate(tag_lists):
        for tag in tags:
            tag_matrix[row_idx, tag_to_idx[tag]] = 1.0

    diff_array = np.asarray(
        [rating_to_diff(r) for r in problems["rating"].tolist()], dtype=np.float32
    )

    np.save(processed_dir / "problem_text_vec.npy", text_vectors)
    np.save(processed_dir / "problem_tags.npy", tag_matrix)
    np.save(processed_dir / "problem_diff.npy", diff_array)
    save_json(tag_names, processed_dir / "tag_names.json")

    # 2. 正样本与留出测试集
    ac_df = interactions[interactions["verdict"] == "OK"].copy()
    ac_df = ac_df.drop_duplicates(subset=["user_id", "problem_id"], keep="first")
    ac_df = ac_df.sort_values(["user_id", "timestamp"])

    train_positive_pairs: list[tuple[int, int]] = []
    test_rows: list[dict] = []
    for uid, group in ac_df.groupby("user_id"):
        held_out = group.tail(2) if len(group) >= 3 else group.iloc[0:0]
        held_out_ids = set(held_out["problem_id"].astype(int).tolist())
        if held_out_ids:
            test_rows.append(
                {
                    "user_id": int(uid),
                    "held_out_problem_ids": json.dumps(sorted(held_out_ids)),
                }
            )
        for row in group.itertuples():
            pid = int(row.problem_id)
            if pid not in held_out_ids:
                train_positive_pairs.append((int(uid), pid))

    # 3. 负样本：必须排除用户提交过的所有题目（含 WA）
    seen_by_user: dict[int, set[int]] = {}
    for row in interactions[["user_id", "problem_id"]].itertuples(index=False):
        seen_by_user.setdefault(int(row.user_id), set()).add(int(row.problem_id))

    all_problem_ids = set(problem_ids)
    neg_per_pos = args.neg or int(cfg["model"]["neg_per_pos"])
    seed = int(cfg["project"].get("seed", 42))
    rng = np.random.default_rng(seed)

    train_rows = []
    for uid, pos_pid in train_positive_pairs:
        seen = seen_by_user.get(uid, set())
        negative_pool = np.asarray(sorted(all_problem_ids - seen - {pos_pid}), dtype=np.int64)
        if len(negative_pool) == 0:
            continue
        for _ in range(neg_per_pos):
            neg_pid = int(rng.choice(negative_pool))
            train_rows.append(
                {
                    "user_id": uid,
                    "pos_problem_id": pos_pid,
                    "neg_problem_id": neg_pid,
                }
            )

    train_df = pd.DataFrame(train_rows, columns=["user_id", "pos_problem_id", "neg_problem_id"])
    train_df.to_csv(samples_dir / "train.csv", index=False)
    test_df = pd.DataFrame(test_rows, columns=["user_id", "held_out_problem_ids"])
    test_df.to_csv(samples_dir / "test.csv", index=False)

    print(f"[04] 题干向量: {text_vectors.shape}, 标签矩阵: {tag_matrix.shape}, 难度: {diff_array.shape}")
    print(f"[04] 正样本用户-题目对: {len(train_positive_pairs)}，训练样本行: {len(train_df)}")
    print(f"[04] 留出测试用户数: {len(test_df)}，每用户留出最后 2 条 AC")
    print(f"[04] train.csv -> {samples_dir / 'train.csv'}")


if __name__ == "__main__":
    main()
