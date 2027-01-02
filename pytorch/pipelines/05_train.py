"""阶段三：训练 Two-Tower 双塔模型并评估 HR@10 / NDCG@10"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from models.two_tower import TwoTower, bpr_loss  # noqa: E402
from utils import load_config, save_json  # noqa: E402


def ndcg_at_k(ranked_ids: list[int], targets: set[int], k: int = 10) -> float:
    dcg = 0.0
    for i, pid in enumerate(ranked_ids[:k]):
        if pid in targets:
            dcg += 1.0 / np.log2(i + 2)
    idcg = sum(1.0 / np.log2(i + 2) for i in range(min(k, len(targets))))
    return dcg / idcg if idcg > 0 else 0.0


def hit_rate_at_k(ranked_ids: list[int], targets: set[int], k: int = 10) -> float:
    return 1.0 if set(ranked_ids[:k]) & targets else 0.0


def evaluate(
    user_vecs: np.ndarray,
    problem_vecs: np.ndarray,
    test_df: pd.DataFrame,
    seen_by_user: dict[int, set[int]],
    k: int = 10,
) -> dict:
    hr_list, ndcg_list = [], []
    for row in test_df.itertuples():
        uid = int(row.user_id)
        if uid >= len(user_vecs):
            continue
        targets = {int(pid) for pid in json.loads(row.held_out_problem_ids)}
        if not targets:
            continue
        scores = problem_vecs @ user_vecs[uid]
        # 评估时屏蔽用户训练阶段已交互过的题目（模拟真实推荐场景）
        for pid in seen_by_user.get(uid, set()):
            if 0 <= pid < len(scores) and pid not in targets:
                scores[pid] = -1e9
        ranked = np.argsort(-scores)[:k].tolist()
        hr_list.append(hit_rate_at_k(ranked, targets, k))
        ndcg_list.append(ndcg_at_k(ranked, targets, k))
    return {
        "HR@10": round(float(np.mean(hr_list)) if hr_list else 0.0, 4),
        "NDCG@10": round(float(np.mean(ndcg_list)) if ndcg_list else 0.0, 4),
        "eval_users": len(hr_list),
    }


def popularity_baseline(train_df: pd.DataFrame, n_problems: int) -> np.ndarray:
    counts = np.bincount(train_df["pos_problem_id"].astype(int).to_numpy(), minlength=n_problems)
    order = np.argsort(-counts)
    return order


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--lr", type=float, default=None)
    parser.add_argument("--processed-dir", default=None)
    parser.add_argument("--samples-dir", default=None)
    parser.add_argument("--checkpoint", default=None)
    parser.add_argument("--metrics", default=None)
    args = parser.parse_args()

    cfg = load_config()
    seed = int(cfg["project"].get("seed", 42))
    torch.manual_seed(seed)
    np.random.seed(seed)

    def _path(value, default):
        path = Path(value) if value else ROOT / default
        if not path.is_absolute():
            path = ROOT / path
        return path

    processed_dir = _path(args.processed_dir, cfg["data"]["processed_dir"])
    samples_dir = _path(args.samples_dir, cfg["data"]["samples_dir"])
    checkpoint_path = _path(args.checkpoint, cfg["model"]["checkpoint"])
    metrics_path = _path(args.metrics, cfg["model"]["metrics"])
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)

    train_df = pd.read_csv(samples_dir / "train.csv")
    test_df = pd.read_csv(samples_dir / "test.csv")
    interactions = pd.read_csv(processed_dir / "interactions.csv")

    text_vecs = np.load(processed_dir / "problem_text_vec.npy").astype(np.float32)
    tag_matrix = np.load(processed_dir / "problem_tags.npy").astype(np.float32)
    diff_array = np.load(processed_dir / "problem_diff.npy").astype(np.float32)
    n_problems, vec_dim = text_vecs.shape
    n_tags = tag_matrix.shape[1]
    n_users = int(interactions["user_id"].max()) + 1

    text_t = torch.from_numpy(text_vecs)
    tag_t = torch.from_numpy(tag_matrix)
    diff_t = torch.from_numpy(diff_array)

    emb_dim = int(cfg["model"]["emb_dim"])
    dropout = float(cfg["model"]["dropout"])
    epochs = args.epochs or int(cfg["model"]["epochs"])
    batch_size = args.batch_size or int(cfg["model"]["batch_size"])
    lr = args.lr or float(cfg["model"]["lr"])
    weight_decay = float(cfg["model"]["weight_decay"])

    model = TwoTower(
        n_users=n_users,
        n_problems=n_problems,
        n_tags=n_tags,
        vec_dim=vec_dim,
        emb_dim=emb_dim,
        dropout=dropout,
    )
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=weight_decay)

    uids_t = torch.tensor(train_df["user_id"].astype(int).to_numpy(), dtype=torch.long)
    pos_t = torch.tensor(train_df["pos_problem_id"].astype(int).to_numpy(), dtype=torch.long)
    neg_t = torch.tensor(train_df["neg_problem_id"].astype(int).to_numpy(), dtype=torch.long)
    n_samples = len(train_df)

    print(
        f"[05] 训练开始: users={n_users}, problems={n_problems}, tags={n_tags}, "
        f"vec_dim={vec_dim}, samples={n_samples}, epochs={epochs}"
    )
    loss_history = []
    for epoch in range(1, epochs + 1):
        model.train()
        perm = torch.randperm(n_samples)
        total_loss = 0.0
        total_batches = 0
        for start in range(0, n_samples, batch_size):
            idx = perm[start : start + batch_size]
            u = uids_t[idx]
            pos_ids = pos_t[idx]
            neg_ids = neg_t[idx]
            pos_score = model(
                u, pos_ids, text_t[pos_ids], tag_t[pos_ids], diff_t[pos_ids]
            )
            neg_score = model(
                u, neg_ids, text_t[neg_ids], tag_t[neg_ids], diff_t[neg_ids]
            )
            loss = bpr_loss(pos_score, neg_score)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total_loss += float(loss.item())
            total_batches += 1
        avg_loss = total_loss / max(1, total_batches)
        loss_history.append(round(avg_loss, 4))
        if epoch == 1 or epoch % 5 == 0 or epoch == epochs:
            print(f"[05] epoch {epoch:02d}/{epochs} loss={avg_loss:.4f}")

    # 评估：导出当前模型向量，计算 HR@10 / NDCG@10 与随机/热门基线
    model.eval()
    with torch.no_grad():
        all_users = torch.arange(n_users, dtype=torch.long)
        all_probs = torch.arange(n_problems, dtype=torch.long)
        user_vecs = model.user_tower(all_users).cpu().numpy()
        problem_vecs = model.problem_tower(
            all_probs, text_t, tag_t, diff_t
        ).cpu().numpy()

    seen_by_user: dict[int, set[int]] = {}
    for row in interactions[["user_id", "problem_id"]].itertuples(index=False):
        seen_by_user.setdefault(int(row.user_id), set()).add(int(row.problem_id))

    metrics = {
        "two_tower": evaluate(user_vecs, problem_vecs, test_df, seen_by_user, k=10),
    }

    rng = np.random.default_rng(seed)
    random_vecs = rng.normal(size=(n_users, emb_dim)).astype(np.float32)
    random_problem_vecs = rng.normal(size=(n_problems, emb_dim)).astype(np.float32)
    random_vecs /= np.linalg.norm(random_vecs, axis=1, keepdims=True) + 1e-9
    random_problem_vecs /= np.linalg.norm(random_problem_vecs, axis=1, keepdims=True) + 1e-9
    metrics["random"] = evaluate(random_vecs, random_problem_vecs, test_df, seen_by_user, k=10)

    pop_order = popularity_baseline(train_df, n_problems)
    pop_hr, pop_ndcg = [], []
    for row in test_df.itertuples():
        targets = {int(pid) for pid in json.loads(row.held_out_problem_ids)}
        uid = int(row.user_id)
        ranked = [int(pid) for pid in pop_order if pid not in seen_by_user.get(uid, set())][:10]
        pop_hr.append(hit_rate_at_k(ranked, targets, 10))
        pop_ndcg.append(ndcg_at_k(ranked, targets, 10))
    metrics["popular"] = {
        "HR@10": round(float(np.mean(pop_hr)) if pop_hr else 0.0, 4),
        "NDCG@10": round(float(np.mean(pop_ndcg)) if pop_ndcg else 0.0, 4),
        "eval_users": len(pop_hr),
    }
    metrics["loss_history"] = loss_history

    torch.save(
        {
            "state_dict": model.state_dict(),
            "n_users": n_users,
            "n_problems": n_problems,
            "n_tags": n_tags,
            "vec_dim": vec_dim,
            "emb_dim": emb_dim,
            "dropout": dropout,
            "epochs": epochs,
        },
        checkpoint_path,
    )
    save_json(metrics, metrics_path)

    print(f"[05] 评估结果: {json.dumps(metrics, ensure_ascii=False, indent=2)}")
    print(f"[05] checkpoint -> {checkpoint_path}")


if __name__ == "__main__":
    main()
