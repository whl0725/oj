"""Flask 在线推荐服务入口

接口：
  GET /health
  GET /recommend?user_id=1&cursor=&size=10[&done_ids=1,2][&tags=dp,greedy]

说明：当前版本不直连 Django 业务库，用户已做题目默认从本地 data/processed/interactions.csv 读取，
也支持调用方通过 done_ids 参数传入；后续接入 Django 时直接传 done_ids 即可。
"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

import numpy as np
from flask import Flask, jsonify, request

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from service.cache import CacheBackend, decode_cursor, encode_cursor  # noqa: E402
from service.recall import recall_topk, score_all  # noqa: E402
from service.rerank import build_reason, build_user_tag_stats, rerank  # noqa: E402
from service.store import DataStore  # noqa: E402
from utils import load_config  # noqa: E402


def parse_int_list(values) -> set[int]:
    result: set[int] = set()
    for raw in values or []:
        for part in str(raw).split(","):
            part = part.strip()
            if not part:
                continue
            try:
                result.add(int(part))
            except ValueError:
                continue
    return result


def parse_str_list(values) -> list[str]:
    result: list[str] = []
    for raw in values or []:
        for part in str(raw).split(","):
            part = part.strip()
            if part:
                result.append(part)
    return result


def create_app(cfg: dict | None = None) -> Flask:
    cfg = cfg or load_config()
    app = Flask(__name__)
    try:
        # 使用 ASCII 转义的 JSON，避免 Windows PowerShell 等客户端按错误编码解析中文
        app.json.ensure_ascii = True
    except Exception:
        pass
    try:
        from flask_cors import CORS

        CORS(app)
    except Exception:
        pass

    state = {
        "store": DataStore(cfg, ROOT),
        "cache": CacheBackend(cfg["service"]),
    }
    rng = random.Random(int(cfg["project"].get("seed", 42)))

    @app.route("/reload", methods=["POST"])
    def reload_service():
        """重新训练完成后热加载新的模型向量与元数据"""
        state["store"] = DataStore(cfg, ROOT)
        state["cache"] = CacheBackend(cfg["service"])
        store_now = state["store"]
        return jsonify(
            {
                "status": "ok",
                "reloaded": True,
                "model_loaded": store_now.available,
                "n_users": store_now.n_users,
                "n_problems": store_now.n_problems,
            }
        )

    @app.route("/health", methods=["GET"])
    def health():
        store = state["store"]
        cache = state["cache"]
        return jsonify(
            {
                "status": "ok",
                "model_loaded": store.available,
                "error": store.error,
                "n_users": store.n_users,
                "n_problems": store.n_problems,
                "cache_backend": cache.backend_name,
            }
        )

    @app.route("/recommend", methods=["GET"])
    def recommend():
        store = state["store"]
        cache = state["cache"]
        if not store.available:
            return (
                jsonify({"code": 503, "msg": store.error, "items": [], "next_cursor": None}),
                503,
            )

        raw_user_id = request.args.get("user_id")
        if raw_user_id is None or str(raw_user_id).strip() == "":
            return (
                jsonify({"code": 400, "msg": "缺少 user_id", "items": [], "next_cursor": None}),
                400,
            )

        service_cfg = cfg["service"]
        default_size = int(service_cfg.get("default_size", 10))
        max_size = int(service_cfg.get("max_size", 50))
        try:
            size = int(request.args.get("size", default_size))
        except (TypeError, ValueError):
            size = default_size
        size = max(1, min(size, max_size))

        decoded = decode_cursor(request.args.get("cursor"))
        uid = store.resolve_user(raw_user_id)
        user_key = str(uid) if uid is not None else str(raw_user_id).strip()

        done_ids = parse_int_list(request.args.getlist("done_ids"))
        if uid is not None:
            done_ids |= store.done_by_user.get(uid, set())
        tags = parse_str_list(request.args.getlist("tags"))

        seen = set(decoded["seen"]) | cache.get_seen(user_key)

        # 用户画像：模型用户向量 -> 历史已做题目向量均值 -> 注册标签向量均值 -> 冷启动热门兜底
        user_vec = store.get_user_vector(uid)
        cold_start = False
        if user_vec is None:
            if done_ids:
                user_vec = store.mean_problem_vector(done_ids)
            elif tags:
                user_vec = store.tag_profile_vector(tags)
            if user_vec is None:
                cold_start = True

        if cold_start:
            # 冷启动：按热门题顺序作为候选，交给后方 MMR/标签配额/探索机制打散
            candidates = [
                (int(pid), 1.0 - idx * 0.001)
                for idx, pid in enumerate(store.popular_ids[:200])
            ]
        else:
            top_k = max(int(cfg["model"].get("recall_top_k", 200)), size * 2)
            candidates = recall_topk(user_vec, store.problem_vecs, k=top_k)
            valid_count = sum(
                1 for pid, _ in candidates if pid not in done_ids and pid not in seen
            )
            if valid_count < size:
                # Top200 过滤后不足一页时使用全量打分兜底
                candidates = score_all(user_vec, store.problem_vecs)

        user_tag_stats = build_user_tag_stats(done_ids, store.problems)
        ranked = rerank(
            user_vec=user_vec,
            candidates=candidates,
            problem_vecs=store.problem_vecs,
            problems=store.problems,
            done_ids=done_ids,
            seen_ids=seen,
            size=size,
            service_cfg=service_cfg,
            rng=rng,
        )

        if not ranked:
            # 候选耗尽：返回提示并按方案重置 seen，便于后续错题重推/下一轮推荐
            cache.clear_seen(user_key)
            return jsonify(
                {
                    "items": [],
                    "next_cursor": None,
                    "message": "已推荐完当前题库",
                }
            )

        done_ratings = [
            store.problems[pid]["rating"] for pid in done_ids if pid in store.problems
        ]
        ability_rating = float(np.mean(done_ratings)) if done_ratings else None

        items = []
        for pid, is_explore in ranked:
            meta = store.problems[pid]
            items.append(
                {
                    "problem_id": meta["problem_id"],
                    "title": meta["title"],
                    "difficulty": meta["difficulty"],
                    "rating": meta["rating"],
                    "tags": meta["tags"],
                    "reason": build_reason(
                        meta["problem_id"],
                        store.problems,
                        user_tag_stats,
                        is_explore=is_explore,
                        ability_rating=ability_rating,
                    ),
                }
            )

        returned_ids = [pid for pid, _ in ranked]
        cache.add_seen(user_key, returned_ids)
        next_seen = seen | set(returned_ids)
        next_cursor = encode_cursor(
            next_seen,
            version=int(service_cfg.get("cursor_ver", 1)),
            pos=int(decoded.get("pos") or 0) + 1,
        )

        response = {
            "items": items,
            "next_cursor": next_cursor,
        }
        if cold_start:
            response["cold_start"] = True
        return jsonify(response)

    return app


app = None


def main() -> None:
    parser = argparse.ArgumentParser(description="Flask 题目推荐服务")
    parser.add_argument("--host", default=None)
    parser.add_argument("--port", type=int, default=None)
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()

    cfg = load_config()
    application = create_app(cfg)
    host = args.host or cfg["service"]["host"]
    port = args.port or int(cfg["service"]["port"])
    print(f"[service] Flask 推荐服务启动: http://{host}:{port}")
    print("[service] GET /recommend?user_id=0&size=10   GET /health")
    application.run(host=host, port=port, debug=args.debug)


if __name__ == "__main__":
    main()
