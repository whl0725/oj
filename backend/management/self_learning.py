"""后台自学习模块：数据源管理、上传额外训练数据、触发 pytorch 重新训练与查看状态"""
from __future__ import annotations

import csv
import io
import json
import os
import subprocess
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from django.conf import settings
from django.utils.html import strip_tags
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from competition.models import Submit
from problem.models import Problem, ProblemTest, SelfLearningTestData

MIN_DB_TRAINING_COUNT = 5000

VERDICT_ALIASES = {
    "OK": "OK",
    "ACCEPTED": "OK",
    "AC": "OK",
    "WRONG_ANSWER": "WRONG_ANSWER",
    "WRONG ANSWER": "WRONG_ANSWER",
    "WA": "WRONG_ANSWER",
    "TIME_LIMIT_EXCEEDED": "TIME_LIMIT_EXCEEDED",
    "TIME LIMIT EXCEEDED": "TIME_LIMIT_EXCEEDED",
    "TLE": "TIME_LIMIT_EXCEEDED",
    "RUNTIME_ERROR": "RUNTIME_ERROR",
    "RUNTIME ERROR": "RUNTIME_ERROR",
    "RE": "RUNTIME_ERROR",
    "MEMORY_LIMIT_EXCEEDED": "MEMORY_LIMIT_EXCEEDED",
    "COMPILATION_ERROR": "COMPILATION_ERROR",
}

STATUS_TO_VERDICT = {
    "Accepted": "OK",
    "Wrong Answer": "WRONG_ANSWER",
    "Time Limit Exceeded": "TIME_LIMIT_EXCEEDED",
    "Runtime Error": "RUNTIME_ERROR",
    "Memory Limit Exceeded": "MEMORY_LIMIT_EXCEEDED",
    "Compilation Error": "COMPILATION_ERROR",
}

DIFFICULTY_TO_RATING = {"1": 1200, "2": 1600, "3": 2000}


def _pytorch_dir() -> Path:
    return Path(settings.PYTORCH_DIR)


def _model_dir() -> Path:
    return Path(settings.RECOMMEND_MODEL_DIR)


def _self_learning_dir() -> Path:
    path = _pytorch_dir() / "data" / "self_learning"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _status_file() -> Path:
    return _self_learning_dir() / "status.json"


def _extra_dir() -> Path:
    path = _pytorch_dir() / "data" / "extra"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _extra_file() -> Path:
    return _extra_dir() / "extra_interactions.csv"


def _test_data_dir() -> Path:
    # 测试数据从数据库专用表导出到该目录，供 pytorch 训练脚本读取
    path = _self_learning_dir() / "test_data"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _test_data_stats() -> dict:
    return {
        "problem_count": SelfLearningTestData.objects.filter(data_type="problem").count(),
        "interaction_count": SelfLearningTestData.objects.filter(data_type="interaction").count(),
    }


def _export_test_data() -> dict:
    """把专用表 self_learning_test_data 中的测试数据导出为 CSV"""
    target_dir = _test_data_dir()
    problems_path = target_dir / "test_problems.csv"
    interactions_path = target_dir / "test_interactions.csv"

    problem_count = 0
    with open(problems_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "problem_id",
                "contest_id",
                "index",
                "title",
                "description",
                "rating",
                "tags",
                "public_tests",
                "private_tests",
            ]
        )
        rows = SelfLearningTestData.objects.filter(data_type="problem").order_by(
            "problem_id", "id"
        )
        for row in rows.iterator():
            payload = row.payload or {}
            writer.writerow(
                [
                    row.problem_id if row.problem_id is not None else payload.get("problem_id", 0),
                    payload.get("contest_id", ""),
                    payload.get("index", ""),
                    payload.get("title", ""),
                    payload.get("description", ""),
                    payload.get("rating", 1600),
                    payload.get("tags", ""),
                    payload.get("public_tests") or "{}",
                    payload.get("private_tests") or "{}",
                ]
            )
            problem_count += 1

    interaction_count = 0
    with open(interactions_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["user_id", "handle", "problem_id", "verdict", "timestamp"])
        rows = SelfLearningTestData.objects.filter(data_type="interaction").order_by("id")
        for row in rows.iterator():
            payload = row.payload or {}
            writer.writerow(
                [
                    payload.get("user_id", 0),
                    row.handle or "",
                    row.problem_id if row.problem_id is not None else 0,
                    row.verdict or "OK",
                    row.timestamp or 0,
                ]
            )
            interaction_count += 1
    return {
        "problems": problem_count,
        "interactions": interaction_count,
        "problems_path": str(problems_path),
        "interactions_path": str(interactions_path),
    }


def _read_status() -> dict:
    path = _status_file()
    if not path.exists():
        return {"state": "idle", "progress": 0, "message": "暂无训练任务"}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"state": "idle", "progress": 0, "message": "暂无训练任务"}


def _write_status(payload: dict) -> None:
    path = _status_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def _read_json(path: Path, default=None):
    if not path.exists():
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _count_csv_rows(path: Path) -> int:
    if not path.exists():
        return 0
    try:
        with open(path, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            next(reader, None)
            return sum(1 for _ in reader)
    except Exception:
        return 0


def _db_training_stats() -> dict:
    problem_ids = list(Problem.objects.filter(is_public=True).values_list("id", flat=True))
    interactions = Submit.objects.filter(problem_id__in=problem_ids).count()
    return {
        "problem_count": len(problem_ids),
        "interaction_count": interactions,
        "meets_threshold": interactions > MIN_DB_TRAINING_COUNT,
        "threshold": MIN_DB_TRAINING_COUNT,
    }


def _normalize_verdict(raw_verdict) -> str:
    text = str(raw_verdict or "OK").strip()
    if not text:
        return "OK"
    key = text.upper()
    if key in VERDICT_ALIASES:
        return VERDICT_ALIASES[key]
    return key.replace(" ", "_")


def _parse_extra_rows(raw_text: str, filename: str = "") -> tuple[list[dict], int]:
    text = (raw_text or "").strip()
    if not text:
        return [], 0
    is_json = filename.lower().endswith(".json") or text.startswith("[") or text.startswith("{")
    if is_json:
        payload = json.loads(text)
        if isinstance(payload, dict):
            payload = payload.get("interactions") or payload.get("data") or []
        raw_rows = payload if isinstance(payload, list) else []
    else:
        lines = [line for line in text.splitlines() if line.strip()]
        known_headers = {
            "handle",
            "username",
            "user",
            "user_id",
            "problem_id",
            "db_problem_id",
            "pid",
            "verdict",
            "status",
            "timestamp",
            "creationtimeseconds",
        }
        first_fields = []
        if lines:
            first_fields = [field.strip().lower() for field in next(csv.reader([lines[0]]))]
        if any(field in known_headers for field in first_fields):
            raw_rows = list(csv.DictReader(io.StringIO(text)))
        else:
            # 支持无表头的 CSV：handle,problem_id,verdict[,timestamp]
            raw_rows = []
            for line in lines:
                parts = next(csv.reader([line]))
                if len(parts) < 3:
                    raw_rows.append({})
                    continue
                row = {
                    "handle": parts[0],
                    "problem_id": parts[1],
                    "verdict": parts[2],
                }
                if len(parts) > 3:
                    row["timestamp"] = parts[3]
                raw_rows.append(row)

    valid_problem_ids = set(Problem.objects.values_list("id", flat=True))
    now_ts = int(time.time())
    normalized = []
    skipped = 0
    for row in raw_rows:
        if not isinstance(row, dict):
            skipped += 1
            continue
        handle = row.get("handle") or row.get("username") or row.get("user") or row.get("user_id")
        pid = row.get("db_problem_id") or row.get("problem_id") or row.get("pid")
        try:
            handle = str(handle).strip()
            pid = int(pid)
        except (TypeError, ValueError):
            skipped += 1
            continue
        if not handle or pid not in valid_problem_ids:
            skipped += 1
            continue
        verdict = _normalize_verdict(row.get("verdict") or row.get("status") or "OK")
        ts_value = row.get("timestamp") or row.get("creationTimeSeconds") or now_ts
        try:
            timestamp = int(ts_value)
        except (TypeError, ValueError):
            timestamp = now_ts
        normalized.append(
            {
                "handle": handle,
                "db_problem_id": pid,
                "verdict": verdict,
                "timestamp": timestamp,
            }
        )
    return normalized, skipped


def _load_extra_rows() -> list[dict]:
    path = _extra_file()
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    except Exception:
        return []


def _save_extra_rows(rows: list[dict]) -> None:
    path = _extra_file()
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["handle", "db_problem_id", "verdict", "timestamp"]
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _export_db_training_data() -> dict:
    target_dir = _self_learning_dir()
    problems = list(
        Problem.objects.filter(is_public=True)
        .order_by("id")
        .prefetch_related("tags")
    )
    problem_ids = [p.id for p in problems]
    tests = {
        pt.problem_id: pt.test
        for pt in ProblemTest.objects.filter(problem_id__in=problem_ids)
    }

    def test_payload(value) -> str:
        inputs, outputs = [], []
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict) and "input" in item and "output" in item:
                    inputs.append(strip_tags(str(item.get("input") or "")))
                    outputs.append(strip_tags(str(item.get("output") or "")))
        return json.dumps({"input": inputs, "output": outputs}, ensure_ascii=False)

    problems_path = target_dir / "db_problems.csv"
    with open(problems_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "db_problem_id",
                "contest_id",
                "index",
                "title",
                "description",
                "rating",
                "tags",
                "public_tests",
                "private_tests",
                "source",
            ]
        )
        for p in problems:
            tags = ",".join(tag.name for tag in p.tags.all())
            rating = DIFFICULTY_TO_RATING.get(str(p.difficulty), 1600)
            writer.writerow(
                [
                    p.id,
                    "",
                    "",
                    p.title or "",
                    strip_tags(p.description or ""),
                    rating,
                    tags,
                    test_payload(p.samples),
                    test_payload(tests.get(p.id)),
                    p.source or "",
                ]
            )

    interactions_path = target_dir / "db_interactions.csv"
    interactions_count = 0
    with open(interactions_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["handle", "db_problem_id", "verdict", "timestamp"])
        rows = (
            Submit.objects.filter(problem_id__in=problem_ids)
            .values_list("user__username", "problem_id", "status", "submit_time")
            .iterator()
        )
        for username, pid, status_text, submit_time in rows:
            verdict = STATUS_TO_VERDICT.get(status_text, "WRONG_ANSWER")
            ts = int(submit_time.timestamp()) if submit_time else int(time.time())
            writer.writerow([username or "unknown", pid, verdict, ts])
            interactions_count += 1
    return {"problems": len(problems), "interactions": interactions_count}


def _is_recent_running(status_payload: dict) -> bool:
    if status_payload.get("state") != "running":
        return False
    started = status_payload.get("started_ts")
    if not started:
        return True
    return (time.time() - float(started)) < 2 * 3600


class SelfLearningOverviewAPIView(APIView):
    """自学习模块概览：数据库/额外/测试数据量与最近训练状态"""

    def get(self, request):
        db_stats = _db_training_stats()
        extra_rows = _load_extra_rows()
        test_stats = _test_data_stats()
        model_dir = _model_dir()
        metrics = _read_json(model_dir / "metrics.json", default={}) or {}
        model_meta = _read_json(model_dir / "model_meta.json", default={}) or {}

        return Response(
            {
                "code": 0,
                "msg": "success",
                "data": {
                    "database": db_stats,
                    "extra": {
                        "interaction_count": len(extra_rows),
                        "preview": extra_rows[:5],
                    },
                    "test": test_stats,
                    "status": _read_status(),
                    "metrics": metrics,
                    "model_meta": model_meta,
                    "extra_file": str(_extra_file()),
                },
            }
        )


class SelfLearningExtraAPIView(APIView):
    """添加/清空额外训练数据（交互记录，关联数据库题目 ID）"""

    def post(self, request):
        raw_text = request.data.get("content") or ""
        uploaded = request.FILES.get("file")
        filename = ""
        if uploaded is not None:
            filename = uploaded.name or ""
            try:
                raw_text = uploaded.read().decode("utf-8-sig")
            except UnicodeDecodeError:
                raw_text = uploaded.read().decode("gbk", errors="ignore")
        try:
            rows, skipped = _parse_extra_rows(str(raw_text), filename)
        except Exception as exc:
            return Response(
                {"code": 1, "msg": f"数据格式解析失败: {exc}", "data": None},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not rows:
            return Response(
                {
                    "code": 1,
                    "msg": "没有解析到有效数据，请检查格式（handle, problem_id, verdict, timestamp）",
                    "data": {"skipped": skipped},
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        existing = _load_extra_rows()
        existing_keys = {
            (r["handle"], str(r["db_problem_id"]), r["verdict"], str(r["timestamp"]))
            for r in existing
            if isinstance(r, dict)
        }
        added = 0
        for row in rows:
            key = (
                row["handle"],
                str(row["db_problem_id"]),
                row["verdict"],
                str(row["timestamp"]),
            )
            if key in existing_keys:
                continue
            existing_keys.add(key)
            existing.append(
                {
                    "handle": row["handle"],
                    "db_problem_id": row["db_problem_id"],
                    "verdict": row["verdict"],
                    "timestamp": row["timestamp"],
                }
            )
            added += 1
        _save_extra_rows(existing)
        return Response(
            {
                "code": 0,
                "msg": f"已添加 {added} 条数据",
                "data": {
                    "added": added,
                    "skipped": skipped,
                    "total": len(existing),
                },
            }
        )

    def delete(self, request):
        _save_extra_rows([])
        return Response(
            {"code": 0, "msg": "已清空添加的数据", "data": {"total": 0}}
        )


class SelfLearningTrainAPIView(APIView):
    """触发重新训练：sources 取 db / extra / test 的组合（必须含 db）"""

    def post(self, request):
        sources = request.data.get("sources")
        if not isinstance(sources, list):
            sources = []
        normalized = []
        for item in sources:
            value = str(item).strip().lower()
            if value in {"db", "extra", "test"} and value not in normalized:
                normalized.append(value)
        if "db" not in normalized:
            return Response(
                {"code": 1, "msg": "训练数据必须包含数据库数据（db）", "data": None},
                status=status.HTTP_400_BAD_REQUEST,
            )

        db_stats = _db_training_stats()
        if not db_stats["meets_threshold"]:
            return Response(
                {
                    "code": 1,
                    "msg": f"数据库数据不足 {MIN_DB_TRAINING_COUNT} 条，暂不能重新训练",
                    "data": db_stats,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if "extra" in normalized and len(_load_extra_rows()) == 0:
            return Response(
                {"code": 1, "msg": "选择了添加数据，但还没有添加任何额外训练数据", "data": None},
                status=status.HTTP_400_BAD_REQUEST,
            )

        test_stats = _test_data_stats()
        if "test" in normalized and (
            test_stats["problem_count"] == 0 or test_stats["interaction_count"] == 0
        ):
            return Response(
                {"code": 1, "msg": "专用测试数据表为空，请先导入测试数据", "data": None},
                status=status.HTTP_400_BAD_REQUEST,
            )

        current_status = _read_status()
        if _is_recent_running(current_status):
            return Response(
                {"code": 1, "msg": "已有训练任务正在运行，请稍后再试", "data": current_status},
                status=status.HTTP_400_BAD_REQUEST,
            )

        export_stats = _export_db_training_data()
        test_export = None
        if "test" in normalized:
            test_export = _export_test_data()

        pytorch_dir = _pytorch_dir()
        script_path = pytorch_dir / "scripts" / "retrain.py"
        python_exe = settings.PYTORCH_PYTHON
        if not Path(python_exe).exists():
            return Response(
                {
                    "code": 1,
                    "msg": f"未找到 pytorch 训练环境: {python_exe}",
                    "data": None,
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        if not script_path.exists():
            return Response(
                {
                    "code": 1,
                    "msg": f"未找到训练脚本: {script_path}",
                    "data": None,
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        job_id = uuid.uuid4().hex[:12]
        started_ts = time.time()
        status_payload = {
            "state": "running",
            "job_id": job_id,
            "sources": normalized,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "started_ts": started_ts,
            "finished_at": None,
            "progress": 1,
            "message": "已创建训练任务，正在准备数据 ...",
            "logs": [
                f"数据库导出：{export_stats['problems']} 道题 / {export_stats['interactions']} 条交互"
            ],
            "metrics": None,
            "result": None,
        }
        _write_status(status_payload)

        command = [
            str(python_exe),
            str(script_path),
            "--sources",
            ",".join(normalized),
            "--status-file",
            str(_status_file()),
            "--db-problems",
            str(_self_learning_dir() / "db_problems.csv"),
            "--db-interactions",
            str(_self_learning_dir() / "db_interactions.csv"),
            "--extra-interactions",
            str(_extra_file()),
            "--test-problems",
            test_export["problems_path"] if test_export else str(_test_data_dir() / "test_problems.csv"),
            "--test-interactions",
            test_export["interactions_path"] if test_export else str(_test_data_dir() / "test_interactions.csv"),
            "--model-dir",
            str(_model_dir()),
        ]
        log_path = _self_learning_dir() / "train.log"
        try:
            log_handle = open(log_path, "a", encoding="utf-8")
            creationflags = 0
            if os.name == "nt":
                creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            subprocess.Popen(
                command,
                cwd=str(pytorch_dir),
                stdout=log_handle,
                stderr=subprocess.STDOUT,
                creationflags=creationflags,
            )
        except Exception as exc:
            failed = dict(status_payload)
            failed.update(
                {
                    "state": "failed",
                    "progress": 100,
                    "message": "启动训练进程失败",
                    "error": str(exc),
                    "finished_at": datetime.now(timezone.utc).isoformat(),
                }
            )
            _write_status(failed)
            return Response(
                {"code": 1, "msg": f"启动训练失败: {exc}", "data": failed},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {
                "code": 0,
                "msg": "训练任务已启动",
                "data": {"job_id": job_id, "sources": normalized, "status": status_payload},
            }
        )


class SelfLearningStatusAPIView(APIView):
    def get(self, request):
        return Response({"code": 0, "msg": "success", "data": _read_status()})
