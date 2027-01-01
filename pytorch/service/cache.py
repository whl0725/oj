"""缓存与游标工具：优先使用 Redis，未配置或连接失败时回退到进程内内存缓存"""
from __future__ import annotations

import base64
import json
import time
from typing import Any


class CacheBackend:
    def __init__(self, service_cfg: dict):
        self.seen_ttl = int(service_cfg.get("seen_ttl_seconds", 604800))
        self.result_ttl = int(service_cfg.get("result_ttl_seconds", 1800))
        self.memory: dict[str, tuple[float, Any]] = {}
        self.redis = None
        redis_url = (service_cfg.get("redis_url") or "").strip()
        if redis_url:
            try:
                import redis

                client = redis.from_url(redis_url, decode_responses=True)
                client.ping()
                self.redis = client
                print(f"[cache] 已连接 Redis: {redis_url}")
            except Exception as exc:
                print(f"[cache] Redis 不可用，回退到内存缓存: {exc}")

    @property
    def backend_name(self) -> str:
        return "redis" if self.redis is not None else "memory"

    def _mem_get(self, key: str):
        item = self.memory.get(key)
        if item is None:
            return None
        expire_at, value = item
        if expire_at and time.time() > expire_at:
            self.memory.pop(key, None)
            return None
        return value

    def _mem_set(self, key: str, value, ttl: int):
        self.memory[key] = (time.time() + ttl if ttl > 0 else 0, value)

    # 已推题号集合
    def get_seen(self, user_key: str) -> set[int]:
        key = f"rec:seen:{user_key}"
        if self.redis is not None:
            members = self.redis.smembers(key)
            return {int(x) for x in members}
        value = self._mem_get(key)
        return set(value) if value else set()

    def add_seen(self, user_key: str, problem_ids: list[int]) -> None:
        if not problem_ids:
            return
        key = f"rec:seen:{user_key}"
        if self.redis is not None:
            self.redis.sadd(key, *[str(int(pid)) for pid in problem_ids])
            self.redis.expire(key, self.seen_ttl)
            return
        seen = self.get_seen(user_key)
        seen.update(int(pid) for pid in problem_ids)
        self._mem_set(key, seen, self.seen_ttl)

    def clear_seen(self, user_key: str) -> None:
        key = f"rec:seen:{user_key}"
        if self.redis is not None:
            self.redis.delete(key)
            return
        self.memory.pop(key, None)

    # 用户向量缓存 / 结果缓存（预留）
    def get_json(self, key: str):
        if self.redis is not None:
            raw = self.redis.get(key)
            if raw is None:
                return None
            try:
                return json.loads(raw)
            except Exception:
                return None
        return self._mem_get(key)

    def set_json(self, key: str, value, ttl: int | None = None) -> None:
        ttl = self.result_ttl if ttl is None else ttl
        if self.redis is not None:
            self.redis.set(key, json.dumps(value, ensure_ascii=False), ex=ttl)
            return
        self._mem_set(key, value, ttl)


def encode_cursor(seen: set[int], version: int = 1, pos: int = 0) -> str:
    payload = {
        "seen": sorted(int(pid) for pid in seen),
        "ver": int(version),
        "pos": int(pos),
    }
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii")


def decode_cursor(cursor: str | None) -> dict:
    if not cursor:
        return {"seen": [], "ver": None, "pos": 0}
    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        raw = base64.urlsafe_b64decode(padded.encode("ascii"))
        data = json.loads(raw.decode("utf-8"))
        seen = [int(x) for x in (data.get("seen") or [])]
        return {
            "seen": seen,
            "ver": data.get("ver"),
            "pos": int(data.get("pos") or 0),
        }
    except Exception:
        return {"seen": [], "ver": None, "pos": 0}
