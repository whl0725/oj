"""阶段一：爬取 Codeforces 用户提交记录

真实模式：调用 Codeforces 公开 API（每次请求间隔 2 秒）
演示模式：--mock 生成本地模拟的 raw_codecontests.jsonl / cf_submissions.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipelines.mock_data import ensure_mock_raw  # noqa: E402
from utils import load_config  # noqa: E402


def fetch_active_handles(api_base: str, limit: int) -> list[str]:
    import requests

    print("[01] 获取 Codeforces 活跃用户列表 ...")
    resp = requests.get(f"{api_base}/user.ratedList", params={"activeOnly": "true"}, timeout=30)
    resp.raise_for_status()
    payload = resp.json()
    if payload.get("status") != "OK":
        raise RuntimeError(f"Codeforces API 返回异常: {payload.get('comment')}")
    handles = [item["handle"] for item in payload.get("result", []) if item.get("handle")]
    return handles[:limit]


def fetch_user_submissions(api_base: str, handle: str, interval: float) -> list[dict]:
    import requests

    time.sleep(interval)
    resp = requests.get(
        f"{api_base}/user.status",
        params={"handle": handle, "count": 10000},
        timeout=30,
    )
    resp.raise_for_status()
    payload = resp.json()
    if payload.get("status") != "OK":
        return []
    return payload.get("result", [])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mock", action="store_true", help="使用本地模拟数据（不访问外网）")
    parser.add_argument("--users", type=int, default=None, help="爬取用户数")
    parser.add_argument("--interval", type=float, default=None, help="请求间隔（秒）")
    parser.add_argument("--incremental", action="store_true", help="保留已有文件做增量追加")
    args = parser.parse_args()

    cfg = load_config()
    raw_dir = ROOT / cfg["data"]["raw_dir"]
    raw_dir.mkdir(parents=True, exist_ok=True)

    if args.mock:
        problems_path, submissions_path = ensure_mock_raw(raw_dir)
        print(f"[01] mock 模式完成：{problems_path} / {submissions_path}")
        return

    api_base = cfg["data"]["cf_api"].rstrip("/")
    limit = args.users or int(cfg["data"]["fetch_users"])
    interval = args.interval if args.interval is not None else float(cfg["data"]["request_interval"])
    out_path = raw_dir / "cf_submissions.jsonl"
    handles = fetch_active_handles(api_base, limit)
    print(f"[01] 开始爬取 {len(handles)} 个用户的提交，限流 {interval}s/次 ...")

    mode = "a" if args.incremental else "w"
    done_handles: set[str] = set()
    if args.incremental and out_path.exists():
        # 增量模式简单跳过已存在记录：按 handle 判断
        with open(out_path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    done_handles.add(json.loads(line).get("handle"))
                except Exception:
                    continue

    total = 0
    with open(out_path, mode, encoding="utf-8") as f:
        for idx, handle in enumerate(handles, 1):
            if handle in done_handles:
                continue
            try:
                records = fetch_user_submissions(api_base, handle, interval)
            except Exception as exc:  # 单个用户失败不中断整体爬取
                print(f"[01] 用户 {handle} 爬取失败: {exc}")
                continue
            for item in records:
                problem = item.get("problem") or {}
                record = {
                    "handle": handle,
                    "verdict": item.get("verdict"),
                    "problem": {
                        "contestId": problem.get("contestId"),
                        "index": problem.get("index"),
                        "rating": problem.get("rating"),
                        "tags": problem.get("tags", []),
                    },
                    "creationTimeSeconds": item.get("creationTimeSeconds"),
                }
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                total += 1
            if idx % 20 == 0:
                print(f"[01] 已处理 {idx}/{len(handles)} 个用户，写入 {total} 条提交")

    print(f"[01] 完成，写入 {total} 条提交 -> {out_path}")


if __name__ == "__main__":
    main()
