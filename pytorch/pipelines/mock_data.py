"""离线演示数据生成器：不依赖外网生成 CodeContests / Codeforces 格式的模拟原始数据。

用于本地快速跑通 02~06 全流程；真实场景请运行 01_fetch_submissions.py 与 02_build_problems.py（不带 --mock）。
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

TAGS = [
    "dp",
    "greedy",
    "math",
    "graph",
    "strings",
    "binary search",
    "data structures",
    "trees",
    "sortings",
    "implementation",
    "number theory",
    "brute force",
]


def load_mock_config() -> dict:
    with open(ROOT / "config.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def ensure_mock_raw(raw_dir: Path | None = None, force: bool = False) -> tuple[Path, Path]:
    cfg = load_mock_config()
    seed = int(cfg.get("project", {}).get("seed", 42))
    mock_cfg = cfg.get("mock", {})
    n_problems = int(mock_cfg.get("problems", 1500))
    n_users = int(mock_cfg.get("users", 300))
    sub_range = mock_cfg.get("submissions_per_user", [30, 90])
    raw_dir = raw_dir or (ROOT / cfg.get("data", {}).get("raw_dir", "data/raw"))
    raw_dir.mkdir(parents=True, exist_ok=True)
    problems_path = raw_dir / "raw_codecontests.jsonl"
    submissions_path = raw_dir / "cf_submissions.jsonl"
    if not force and problems_path.exists() and submissions_path.exists():
        return problems_path, submissions_path

    rng = random.Random(seed)

    problems = []
    for i in range(n_problems):
        contest_id = i // 8 + 1
        index = chr(65 + i % 8)
        rating = 1000 + (i * 37) % 1201
        tags = rng.sample(TAGS, k=rng.randint(1, 3))
        desc = (
            f"题目 {i + 1}（{index}）：给定一个长度为 n 的数组 a 以及参数 k，"
            f"请使用 {tags[0]} 的方法求出满足条件的结果，并输出答案对 1e9+7 取模后的值。"
            f"数据范围 n <= 2e5，时间限制 2 秒，空间限制 256 MB。"
        )
        problems.append(
            {
                "cf_contest_id": contest_id,
                "cf_index": index,
                "cf_rating": rating,
                "cf_tags": tags,
                "name": f"{index}. {tags[0].title()} Practice {i + 1}",
                "description": desc,
                "public_tests": {"input": ["3\n1 2 3", "2\n4 5"], "output": ["6", "9"]},
                "private_tests": {
                    "input": ["1\n1", "4\n2 2 2 2", "3\n5 1 4"],
                    "output": ["1", "8", "10"],
                },
                "generated_tests": {"input": ["1\n0"], "output": ["0"]},
                "source": 2,
                "type": "PROGRAMMING",
            }
        )

    # 故意加入若干脏数据，验证 02_build_problems.py 的清洗规则
    base = dict(problems[0])
    dirty = [
        {**base, "cf_contest_id": 9001, "cf_index": "A", "source": 1},
        {**base, "cf_contest_id": 100001, "cf_index": "A"},
        {**base, "cf_contest_id": 9002, "cf_index": "B", "cf_rating": 3500},
        {**base, "cf_contest_id": 9003, "cf_index": "C", "description": "太短"},
        {**base, "cf_contest_id": 9004, "cf_index": "D", "private_tests": {"input": ["1"], "output": ["1"]}},
        {**base, "cf_contest_id": 9005, "cf_index": "E", "type": "QUESTION"},
        dict(base),  # 重复题目
    ]
    problems.extend(dirty)

    with open(problems_path, "w", encoding="utf-8") as f:
        for row in problems:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    verdicts = ["OK", "WRONG_ANSWER", "TIME_LIMIT_EXCEEDED", "RUNTIME_ERROR"]
    verdict_weights = [0.5, 0.3, 0.12, 0.08]
    with open(submissions_path, "w", encoding="utf-8") as f:
        for uid in range(n_users):
            handle = f"mock_user_{uid:04d}"
            n_sub = rng.randint(int(sub_range[0]), int(sub_range[1]))
            preferred = rng.sample(TAGS, k=3)
            base_ts = 1_600_000_000 + uid * 100_000
            # 用户题库：偏好标签的题更容易被提交
            user_pool = []
            for p in problems[:n_problems]:
                # 模拟真实用户的标签偏好：偏好标签题目被提交概率更高，让双塔能学到可泛化的信号
                weight = 6 if any(t in preferred for t in p["cf_tags"]) else 1
                user_pool.extend([p] * weight)
            for j in range(n_sub):
                p = rng.choice(user_pool)
                verdict = rng.choices(verdicts, weights=verdict_weights, k=1)[0]
                record = {
                    "handle": handle,
                    "verdict": verdict,
                    "problem": {
                        "contestId": p["cf_contest_id"],
                        "index": p["cf_index"],
                        "rating": p["cf_rating"],
                        "tags": p["cf_tags"],
                    },
                    "creationTimeSeconds": base_ts + j * 97,
                }
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        # Gym 题目提交，用于验证 03 中 contestId < 100000 过滤
        f.write(
            json.dumps(
                {
                    "handle": "mock_user_0000",
                    "verdict": "OK",
                    "problem": {"contestId": 100123, "index": "A"},
                    "creationTimeSeconds": 1_700_000_000,
                }
            )
            + "\n"
        )

    return problems_path, submissions_path


if __name__ == "__main__":
    p, s = ensure_mock_raw(force=True)
    print(f"mock raw problems: {p}")
    print(f"mock raw submissions: {s}")
