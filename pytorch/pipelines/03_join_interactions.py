"""阶段一：按 (contestId, index) 精确对齐题目与 Codeforces 提交，生成 interactions.csv"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils import load_config, save_json  # noqa: E402


def main() -> None:
    cfg = load_config()
    processed_dir = ROOT / cfg["data"]["processed_dir"]
    raw_dir = ROOT / cfg["data"]["raw_dir"]
    problems = pd.read_csv(processed_dir / "problems.csv")
    submissions_path = raw_dir / "cf_submissions.jsonl"
    if not submissions_path.exists():
        raise FileNotFoundError("缺少 cf_submissions.jsonl，请先运行 pipelines/01_fetch_submissions.py")

    key_to_problem = {
        (int(row.contest_id), str(row.index)): int(row.problem_id)
        for row in problems.itertuples()
    }

    matched_records = []
    total = 0
    gym_skipped = 0
    handles = set()
    with open(submissions_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            total += 1
            item = json.loads(line)
            problem = item.get("problem") or {}
            contest_id = problem.get("contestId")
            index = problem.get("index")
            if contest_id is None or index is None:
                continue
            try:
                contest_id = int(contest_id)
            except (TypeError, ValueError):
                continue
            if contest_id >= 100000:
                gym_skipped += 1
                continue
            problem_id = key_to_problem.get((contest_id, str(index)))
            if problem_id is None:
                continue
            handle = str(item.get("handle") or "").strip()
            if not handle:
                continue
            handles.add(handle)
            matched_records.append(
                {
                    "handle": handle,
                    "problem_id": problem_id,
                    "verdict": "OK" if item.get("verdict") == "OK" else (item.get("verdict") or "OTHER"),
                    "timestamp": int(item.get("creationTimeSeconds") or 0),
                }
            )

    if not matched_records:
        raise RuntimeError("join 后没有命中任何交互，请检查题目与提交是否来自同一批数据")

    handle_list = sorted(handles)
    handle_to_uid = {h: idx for idx, h in enumerate(handle_list)}
    df = pd.DataFrame(matched_records)
    df["user_id"] = df["handle"].map(handle_to_uid)
    df = df[["user_id", "handle", "problem_id", "verdict", "timestamp"]]
    df = df.sort_values(["user_id", "timestamp"]).reset_index(drop=True)

    out_path = processed_dir / "interactions.csv"
    df.to_csv(out_path, index=False)
    save_json(handle_to_uid, processed_dir / "user_map.json")

    unique_users = df["user_id"].nunique()
    unique_problems = df["problem_id"].nunique()
    density = len(df) / (unique_users * max(1, len(problems))) * 100
    print(f"[03] 原始提交 {total} 条，跳过 Gym {gym_skipped} 条，对齐命中 {len(df)} 条")
    print(f"[03] 唯一用户 {unique_users}，唯一题目 {unique_problems}，交互密度 {density:.2f}%")
    print(f"[03] interactions.csv -> {out_path}")


if __name__ == "__main__":
    main()
