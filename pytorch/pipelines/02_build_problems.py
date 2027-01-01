"""阶段一：清洗 CodeContests 题目并生成 problems.csv / problem_tags.csv

真实模式：使用 datasets 加载 deepmind/code_contests
演示模式：--mock 读取本地模拟原始题目（与 01 --mock 共用同一份数据）
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipelines.mock_data import ensure_mock_raw  # noqa: E402
from utils import load_config  # noqa: E402


def load_raw_problems(use_mock: bool) -> list[dict]:
    if use_mock:
        raw_problems_path, _ = ensure_mock_raw()
        records = []
        with open(raw_problems_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    records.append(json.loads(line))
        return records

    from datasets import load_dataset  # 真实模式才需要 datasets

    cfg = load_config()
    ds = load_dataset(cfg["data"]["hf_code_contests"], split="train")
    return list(ds)


def clean_problems(records: list[dict]) -> list[dict]:
    cfg = load_config()["data"]
    rating_min = int(cfg["rating_min"])
    rating_max = int(cfg["rating_max"])
    min_desc = int(cfg["min_description_len"])
    min_private = int(cfg["min_private_tests"])

    cleaned = []
    seen_keys = set()
    duplicate_count = 0
    for item in records:
        source = item.get("source", 2)
        if source != 2:
            continue
        contest_id = item.get("cf_contest_id")
        index = item.get("cf_index")
        try:
            contest_id = int(contest_id)
        except (TypeError, ValueError):
            continue
        if contest_id >= 100000:
            continue
        problem_type = item.get("type", "PROGRAMMING")
        if problem_type != "PROGRAMMING":
            continue
        if not contest_id or not index:
            continue
        description = item.get("description") or ""
        if len(description) < min_desc:
            continue
        private_tests = item.get("private_tests") or {}
        private_inputs = private_tests.get("input") or []
        if len(private_inputs) < min_private:
            continue
        try:
            rating = int(item.get("cf_rating") or 0)
        except (TypeError, ValueError):
            continue
        if not (rating_min <= rating <= rating_max):
            continue
        key = (contest_id, str(index))
        if key in seen_keys:
            duplicate_count += 1
            continue
        seen_keys.add(key)
        tags = item.get("cf_tags") or []
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",") if t.strip()]
        cleaned.append(
            {
                "problem_id": len(cleaned),
                "contest_id": contest_id,
                "index": str(index),
                "title": item.get("name") or f"{contest_id}{index}",
                "description": description,
                "rating": rating,
                "tags": ",".join(tags),
                "public_tests": json.dumps(item.get("public_tests") or {}, ensure_ascii=False),
                "private_tests": json.dumps(private_tests, ensure_ascii=False),
            }
        )
    print(f"[02] 清洗后题目数: {len(cleaned)}，剔除重复: {duplicate_count}")
    return cleaned


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mock", action="store_true", help="使用本地模拟题目数据")
    args = parser.parse_args()

    cfg = load_config()
    processed_dir = ROOT / cfg["data"]["processed_dir"]
    processed_dir.mkdir(parents=True, exist_ok=True)

    records = load_raw_problems(args.mock)
    cleaned = clean_problems(records)
    if not cleaned:
        raise RuntimeError("清洗后没有可用题目，请检查原始数据或配置的过滤条件")

    df = pd.DataFrame(cleaned)
    problems_path = processed_dir / "problems.csv"
    df.to_csv(problems_path, index=False)

    tag_rows = []
    tag_counter = Counter()
    for row in cleaned:
        tags = [t for t in row["tags"].split(",") if t]
        for tag in tags:
            tag_counter[tag] += 1
            tag_rows.append({"problem_id": row["problem_id"], "tag": tag})
    pd.DataFrame(tag_rows).to_csv(processed_dir / "problem_tags.csv", index=False)

    print(f"[02] problems.csv -> {problems_path} ({len(df)} 行)")
    print(f"[02] 标签总数: {len(tag_counter)}，Top 标签: {tag_counter.most_common(5)}")


if __name__ == "__main__":
    main()
