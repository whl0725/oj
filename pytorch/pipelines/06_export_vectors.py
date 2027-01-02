"""阶段三：导出用户向量与题目向量，供线上服务召回使用"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from models.two_tower import TwoTower  # noqa: E402
from utils import load_config, save_json  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--processed-dir", default=None)
    parser.add_argument("--checkpoint", default=None)
    parser.add_argument("--user-vec", default=None)
    parser.add_argument("--problem-vec", default=None)
    parser.add_argument("--meta", default=None)
    args = parser.parse_args()

    def _path(value, default):
        path = Path(value) if value else ROOT / default
        if not path.is_absolute():
            path = ROOT / path
        return path

    cfg = load_config()
    processed_dir = _path(args.processed_dir, cfg["data"]["processed_dir"])
    checkpoint_path = _path(args.checkpoint, cfg["model"]["checkpoint"])
    user_vec_path = _path(args.user_vec, cfg["model"]["user_vec"])
    problem_vec_path = _path(args.problem_vec, cfg["model"]["problem_vec"])
    meta_path = _path(args.meta, "models/checkpoints/model_meta.json")
    for p in [user_vec_path.parent, problem_vec_path.parent, meta_path.parent]:
        p.mkdir(parents=True, exist_ok=True)
    if not checkpoint_path.exists():
        raise FileNotFoundError("缺少模型 checkpoint，请先运行 pipelines/05_train.py")

    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    model = TwoTower(
        n_users=int(checkpoint["n_users"]),
        n_problems=int(checkpoint["n_problems"]),
        n_tags=int(checkpoint["n_tags"]),
        vec_dim=int(checkpoint["vec_dim"]),
        emb_dim=int(checkpoint["emb_dim"]),
        dropout=float(checkpoint.get("dropout", 0.2)),
    )
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()

    text_vecs = np.load(processed_dir / "problem_text_vec.npy").astype(np.float32)
    tag_matrix = np.load(processed_dir / "problem_tags.npy").astype(np.float32)
    diff_array = np.load(processed_dir / "problem_diff.npy").astype(np.float32)

    n_users = int(checkpoint["n_users"])
    n_problems = int(checkpoint["n_problems"])
    with torch.no_grad():
        user_ids = torch.arange(n_users, dtype=torch.long)
        problem_ids = torch.arange(n_problems, dtype=torch.long)
        user_vecs = model.user_tower(user_ids).cpu().numpy().astype(np.float32)
        problem_vecs = model.problem_tower(
            problem_ids,
            torch.from_numpy(text_vecs),
            torch.from_numpy(tag_matrix),
            torch.from_numpy(diff_array),
        ).cpu().numpy().astype(np.float32)

    np.save(user_vec_path, user_vecs)
    np.save(problem_vec_path, problem_vecs)

    save_json(
        {
            "n_users": n_users,
            "n_problems": n_problems,
            "n_tags": int(checkpoint["n_tags"]),
            "vec_dim": int(checkpoint["vec_dim"]),
            "emb_dim": int(checkpoint["emb_dim"]),
            "user_vec_shape": list(user_vecs.shape),
            "problem_vec_shape": list(problem_vecs.shape),
        },
        meta_path,
    )
    print(f"[06] user_vec.npy: {user_vecs.shape} -> {user_vec_path}")
    print(f"[06] problem_vec.npy: {problem_vecs.shape} -> {problem_vec_path}")


if __name__ == "__main__":
    main()
