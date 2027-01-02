"""后台自学习：按选定数据源（数据库 / 额外添加 / 测试数据）合并数据并重新训练导出模型"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
import traceback
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils import load_config  # noqa: E402


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class StatusWriter:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.data = {}
        if path.exists():
            try:
                self.data = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                self.data = {}
        self.data.setdefault("logs", [])
        self.data.setdefault("started_at", now_iso())
        self.data.setdefault("started_ts", time.time())
        self.data["state"] = "running"

    def update(self, **kwargs) -> None:
        self.data.update(kwargs)
        self.data["updated_at"] = now_iso()
        self.data["logs"] = list(self.data.get("logs") or [])[-60:]
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.path)

    def log(self, text: str, **kwargs) -> None:
        logs = list(self.data.get("logs") or [])
        logs.append(text)
        self.data["logs"] = logs[-60:]
        if kwargs:
            self.data.update(kwargs)
        self.update()


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def source_key_from_source(source: str) -> str:
    text = str(source or "").strip()
    match = re.match(r"^Codeforces:(\d+)([A-Za-z0-9]+)$", text)
    if not match:
        return ""
    return f"Codeforces:{match.group(1)}{match.group(2)}"


def source_key_from_test(row: dict) -> str:
    contest_id = str(row.get("contest_id") or "").strip()
    index = str(row.get("index") or "").strip()
    if not contest_id or not index:
        return ""
    return f"Codeforces:{contest_id}{index}"


def parse_contest_index(source: str) -> tuple[int, str]:
    match = re.match(r"^Codeforces:(\d+)([A-Za-z0-9]+)$", str(source or "").strip())
    if match:
        return int(match.group(1)), match.group(2)
    return 0, ""


def run_step(
    status: StatusWriter,
    name: str,
    command: list[str],
    start_progress: int,
    end_progress: int,
) -> None:
    status.update(progress=start_progress, message=f"{name} ...")
    status.log(f"==> {name}: {' '.join(command)}")
    process = subprocess.Popen(
        command,
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert process.stdout is not None
    epoch_pattern = re.compile(r"epoch\s+(\d+)\s*/\s*(\d+)")
    for line in process.stdout:
        text = line.strip()
        if not text:
            continue
        logs = list(status.data.get("logs") or [])
        logs.append(text)
        status.data["logs"] = logs[-60:]
        match = epoch_pattern.search(text)
        if match and int(match.group(2)) > 0:
            current, total = int(match.group(1)), int(match.group(2))
            progress = start_progress + int((end_progress - start_progress) * current / total)
            status.update(progress=progress, message=f"{name}（{current}/{total}）...")
        else:
            status.update(progress=start_progress, message=f"{name} ...")
    code = process.wait()
    if code != 0:
        raise RuntimeError(f"{name} 失败，退出码 {code}")
    status.update(progress=end_progress, message=f"{name} 完成")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", required=True, help="db,extra,test 中任意组合（含 db）")
    parser.add_argument("--status-file", required=True)
    parser.add_argument("--db-problems", required=True)
    parser.add_argument("--db-interactions", required=True)
    parser.add_argument("--extra-interactions", default="")
    parser.add_argument("--test-problems", default="")
    parser.add_argument("--test-interactions", default="")
    parser.add_argument("--model-dir", default=str(ROOT / "models" / "checkpoints"))
    parser.add_argument("--epochs", type=int, default=None)
    args = parser.parse_args()

    sources = [s.strip().lower() for s in str(args.sources).split(",") if s.strip()]
    status = StatusWriter(Path(args.status_file))
    model_dir = Path(args.model_dir)
    if not model_dir.is_absolute():
        model_dir = ROOT / model_dir
    model_dir.mkdir(parents=True, exist_ok=True)

    work_dir = ROOT / "data" / "self_learning" / "merged"
    samples_dir = ROOT / "data" / "self_learning" / "samples"
    work_dir.mkdir(parents=True, exist_ok=True)
    samples_dir.mkdir(parents=True, exist_ok=True)

    try:
        started = time.time()
        status.update(
            state="running",
            progress=5,
            message="读取数据源 ...",
            sources=sources,
            error=None,
        )

        # 1. 题目主表（统一使用数据库题目，内部 id 0..N-1 并保存映射）
        db_problems = read_csv(Path(args.db_problems))
        if not db_problems:
            raise RuntimeError("数据库题目数据为空，无法训练")
        db_problems.sort(key=lambda r: int(r["db_problem_id"]))
        internal_to_db = []
        db_to_internal = {}
        source_to_internal = {}
        merged_problems = []
        for internal_id, row in enumerate(db_problems):
            db_pid = int(row["db_problem_id"])
            internal_to_db.append(db_pid)
            db_to_internal[db_pid] = internal_id
            source_key = source_key_from_source(row.get("source") or "")
            if source_key:
                source_to_internal[source_key] = internal_id
            contest_id, index = parse_contest_index(row.get("source") or "")
            merged_problems.append(
                {
                    "problem_id": internal_id,
                    "contest_id": contest_id,
                    "index": index,
                    "title": row.get("title") or f"Problem {db_pid}",
                    "description": row.get("description") or "",
                    "rating": row.get("rating") or 1600,
                    "tags": row.get("tags") or "",
                    "public_tests": row.get("public_tests") or "{}",
                    "private_tests": row.get("private_tests") or "{}",
                }
            )

        # 2. 合并交互数据（按数据源统计，完全重复记录去重）
        merged_interactions = []
        source_counts = {}
        skipped_counts = {}

        def append_interactions(rows: list[dict], source_name: str, mapper) -> None:
            added = 0
            skipped = 0
            # 仅在单个数据源内去重；不同数据源（例如数据库数据 + 测试数据）保留各自样本参与训练
            local_seen = set()
            for row in rows:
                handle = str(row.get("handle") or row.get("username") or "").strip()
                internal_pid = mapper(row)
                if not handle or internal_pid is None:
                    skipped += 1
                    continue
                try:
                    timestamp = int(float(row.get("timestamp") or 0))
                except (TypeError, ValueError):
                    timestamp = int(time.time())
                verdict = str(row.get("verdict") or "OK").strip() or "OK"
                key = (handle, internal_pid, verdict, timestamp)
                if key in local_seen:
                    skipped += 1
                    continue
                local_seen.add(key)
                merged_interactions.append(
                    {
                        "handle": handle,
                        "problem_id": internal_pid,
                        "verdict": verdict,
                        "timestamp": timestamp,
                    }
                )
                added += 1
            source_counts[source_name] = added
            skipped_counts[source_name] = skipped
            status.log(f"数据源 {source_name}: 新增 {added} 条交互，跳过/重复 {skipped} 条")

        def map_db_row(row: dict):
            try:
                db_pid = int(row.get("db_problem_id") or row.get("problem_id"))
            except (TypeError, ValueError):
                return None
            return db_to_internal.get(db_pid)

        if "db" in sources:
            append_interactions(read_csv(Path(args.db_interactions)), "db", map_db_row)

        if "extra" in sources:
            append_interactions(read_csv(Path(args.extra_interactions)), "extra", map_db_row)

        if "test" in sources:
            test_pid_to_internal = {}
            for row in read_csv(Path(args.test_problems)):
                try:
                    test_pid = int(row.get("problem_id"))
                except (TypeError, ValueError):
                    continue
                key = source_key_from_test(row)
                if key and key in source_to_internal:
                    test_pid_to_internal[test_pid] = source_to_internal[key]

            def map_test_row(row: dict):
                try:
                    test_pid = int(row.get("problem_id"))
                except (TypeError, ValueError):
                    return None
                return test_pid_to_internal.get(test_pid)

            append_interactions(
                read_csv(Path(args.test_interactions)), "test", map_test_row
            )

        if not merged_interactions:
            raise RuntimeError("合并后没有有效交互数据，无法训练")

        handles = sorted({row["handle"] for row in merged_interactions})
        handle_to_user = {handle: idx for idx, handle in enumerate(handles)}
        merged_interactions.sort(
            key=lambda r: (handle_to_user[r["handle"]], int(r["timestamp"]))
        )

        # 3. 写合并后的标准数据文件
        problems_path = work_dir / "problems.csv"
        with open(problems_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "problem_id",
                    "contest_id",
                    "index",
                    "title",
                    "description",
                    "rating",
                    "tags",
                    "public_tests",
                    "private_tests",
                ],
            )
            writer.writeheader()
            for row in merged_problems:
                writer.writerow(row)

        interactions_path = work_dir / "interactions.csv"
        with open(interactions_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=["user_id", "handle", "problem_id", "verdict", "timestamp"]
            )
            writer.writeheader()
            for row in merged_interactions:
                writer.writerow(
                    {
                        "user_id": handle_to_user[row["handle"]],
                        "handle": row["handle"],
                        "problem_id": row["problem_id"],
                        "verdict": row["verdict"],
                        "timestamp": row["timestamp"],
                    }
                )

        (work_dir / "problem_id_map.json").write_text(
            json.dumps(
                {
                    "internal_to_db": internal_to_db,
                    "db_to_internal": {str(k): v for k, v in db_to_internal.items()},
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        (work_dir / "user_map.json").write_text(
            json.dumps(handle_to_user, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        status.update(
            progress=15,
            message=(
                f"数据准备完成：题目 {len(merged_problems)}，用户 {len(handles)}，"
                f"交互 {len(merged_interactions)}"
            ),
            result={
                "source_counts": source_counts,
                "skipped_counts": skipped_counts,
                "problem_count": len(merged_problems),
                "user_count": len(handles),
                "interaction_count": len(merged_interactions),
            },
        )

        # 4. 特征与样本 -> 训练 -> 导出候选产物
        python_exe = sys.executable
        run_step(
            status,
            "生成题目特征与训练样本",
            [
                python_exe,
                str(ROOT / "pipelines" / "04_build_samples.py"),
                "--processed-dir",
                str(work_dir),
                "--samples-dir",
                str(samples_dir),
            ],
            20,
            35,
        )

        candidate_checkpoint = model_dir / "two_tower_candidate.pt"
        candidate_metrics = model_dir / "metrics_candidate.json"
        train_cmd = [
            python_exe,
            str(ROOT / "pipelines" / "05_train.py"),
            "--processed-dir",
            str(work_dir),
            "--samples-dir",
            str(samples_dir),
            "--checkpoint",
            str(candidate_checkpoint),
            "--metrics",
            str(candidate_metrics),
        ]
        if args.epochs:
            train_cmd.extend(["--epochs", str(args.epochs)])
        run_step(status, "训练 Two-Tower 模型", train_cmd, 35, 85)

        candidate_user_vec = model_dir / "user_vec_candidate.npy"
        candidate_problem_vec = model_dir / "problem_vec_candidate.npy"
        candidate_meta = model_dir / "model_meta_candidate.json"
        run_step(
            status,
            "导出用户/题目向量",
            [
                python_exe,
                str(ROOT / "pipelines" / "06_export_vectors.py"),
                "--processed-dir",
                str(work_dir),
                "--checkpoint",
                str(candidate_checkpoint),
                "--user-vec",
                str(candidate_user_vec),
                "--problem-vec",
                str(candidate_problem_vec),
                "--meta",
                str(candidate_meta),
            ],
            85,
            94,
        )

        # 5. 覆盖线上产物 + 同步服务元数据
        status.update(progress=95, message="更新线上模型文件 ...")
        shutil.copyfile(candidate_checkpoint, model_dir / "two_tower.pt")
        shutil.copyfile(candidate_user_vec, model_dir / "user_vec.npy")
        shutil.copyfile(candidate_problem_vec, model_dir / "problem_vec.npy")
        shutil.copyfile(candidate_meta, model_dir / "model_meta.json")
        shutil.copyfile(candidate_metrics, model_dir / "metrics.json")
        shutil.copyfile(work_dir / "problem_id_map.json", model_dir / "problem_id_map.json")

        service_data_dir = model_dir / "service_data"
        service_data_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(problems_path, service_data_dir / "problems.csv")
        shutil.copyfile(interactions_path, service_data_dir / "interactions.csv")
        shutil.copyfile(work_dir / "user_map.json", service_data_dir / "user_map.json")

        # 清理候选文件
        for temp_file in [
            candidate_checkpoint,
            candidate_user_vec,
            candidate_problem_vec,
            candidate_meta,
            candidate_metrics,
        ]:
            try:
                temp_file.unlink()
            except OSError:
                pass

        # 6. 通知 Flask 推荐服务热加载新模型
        status.update(progress=97, message="通知推荐服务热加载模型 ...")
        try:
            request = urllib.request.Request(
                "http://127.0.0.1:8001/reload", data=b"{}", method="POST"
            )
            request.add_header("Content-Type", "application/json")
            with urllib.request.urlopen(request, timeout=5) as response:
                status.log(f"推荐服务热加载成功: {response.status}")
        except Exception as exc:
            status.log(f"推荐服务未启动或热加载失败（重启服务后生效）: {exc}")

        metrics = {}
        try:
            metrics = json.loads((model_dir / "metrics.json").read_text(encoding="utf-8"))
        except Exception:
            metrics = {}

        result = status.data.get("result") or {}
        result.update(
            {
                "elapsed_seconds": round(time.time() - started, 1),
                "metrics": metrics,
            }
        )
        status.update(
            state="success",
            progress=100,
            message="模型重新训练完成并已更新",
            finished_at=now_iso(),
            result=result,
            metrics=metrics,
        )
    except Exception as exc:
        status.log(f"训练失败: {exc}")
        status.log(traceback.format_exc())
        status.update(
            state="failed",
            progress=100,
            message="训练失败",
            error=str(exc),
            finished_at=now_iso(),
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
