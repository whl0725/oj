"""将 pytorch/data/processed 下清洗后的训练数据导出为 OJ 现有业务表 SQL。

映射规则（已与用户确认）：
  - 题目写入 problem / problem_tag / problem_tags / problem_test
  - rating 映射为 difficulty：<=1400 -> '1'(Low)，1401~1800 -> '2'(Mid)，>1800 -> '3'(High)，丢弃 rating
  - public_tests -> samples / run_test，private_tests -> problem_test.test
  - interactions 中的 handle 新建为 user + user_profile（普通用户，密码不可用）
  - interactions 写入 submission：code=''，language='cpp'，result=NULL，competition_id=NULL，
    verdict 转为 Accepted / Wrong Answer / Time Limit Exceeded / Runtime Error

用法：
  python scripts/export_oj_sql.py --execute
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent

STATUS_MAP = {
    "OK": "Accepted",
    "WRONG_ANSWER": "Wrong Answer",
    "TIME_LIMIT_EXCEEDED": "Time Limit Exceeded",
    "RUNTIME_ERROR": "Runtime Error",
    "MEMORY_LIMIT_EXCEEDED": "Memory Limit Exceeded",
    "COMPILATION_ERROR": "Compilation Error",
}

LANGUAGES_JSON = json.dumps(
    {"c": "c", "cpp": "cpp", "java": "java", "golang": "golang", "python": "python"},
    ensure_ascii=False,
)
TIME_LIMIT_JSON = json.dumps(
    {"c": "2000", "cpp": "2000", "java": "2000", "golang": "2000", "python": "2000"},
    ensure_ascii=False,
)
MEMORY_LIMIT_JSON = json.dumps(
    {"c": "256", "cpp": "256", "java": "256", "golang": "256", "python": "256"},
    ensure_ascii=False,
)


def sql_str(value) -> str:
    if value is None:
        return "NULL"
    text = str(value)
    text = text.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("\r", "\\r")
    text = text.replace("\x00", "")
    return f"'{text}'"


def format_ts(epoch_seconds: int) -> str:
    # USE_TZ=True 时 Django 在 MySQL 中存 UTC naive datetime
    dt = datetime.fromtimestamp(int(epoch_seconds), tz=timezone.utc)
    return dt.strftime("%Y-%m-%d %H:%M:%S.%f")


def pairs_from_tests(raw_json: str) -> list[dict]:
    try:
        data = json.loads(raw_json) if raw_json else {}
    except Exception:
        data = {}
    inputs = data.get("input") or []
    outputs = data.get("output") or []
    count = min(len(inputs), len(outputs))
    return [{"input": inputs[i], "output": outputs[i]} for i in range(count)]


def rating_to_difficulty(rating: int) -> str:
    if rating <= 1400:
        return "1"
    if rating <= 1800:
        return "2"
    return "3"


def make_insert(schema: str, table: str, columns: list[str], rows: list[str], chunk: int = 500) -> list[str]:
    statements = []
    for start in range(0, len(rows), chunk):
        part = rows[start : start + chunk]
        statements.append(
            f"INSERT INTO {schema}.{table} ({', '.join(columns)}) VALUES\n"
            + ",\n".join(part)
            + ";"
        )
    return statements


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=str(ROOT / "data" / "processed"))
    parser.add_argument("--output", default=str(REPO_ROOT / "backend" / "data" / "sql" / "recommendation_training_data.sql"))
    parser.add_argument("--schema", default="oj")
    parser.add_argument("--created-by-id", type=int, default=1)
    parser.add_argument("--problem-start-id", type=int, default=21)
    parser.add_argument("--test-start-id", type=int, default=14)
    parser.add_argument("--tag-start-id", type=int, default=13)
    parser.add_argument("--problem-tag-start-id", type=int, default=12)
    parser.add_argument("--user-start-id", type=int, default=1038)
    parser.add_argument("--profile-start-id", type=int, default=6)
    parser.add_argument("--submission-start-id", type=int, default=1410)
    parser.add_argument("--execute", action="store_true", help="生成 SQL 后直接导入数据库")
    parser.add_argument("--env-file", default=str(REPO_ROOT / "backend" / ".env"))
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    with open(data_dir / "problems.csv", "r", encoding="utf-8") as f:
        problems = list(csv.DictReader(f))
    with open(data_dir / "interactions.csv", "r", encoding="utf-8") as f:
        interactions = list(csv.DictReader(f))

    problems.sort(key=lambda r: int(r["problem_id"]))
    handles = sorted({str(r["handle"]).strip() for r in interactions if str(r["handle"]).strip()})
    tag_names = sorted(
        {
            tag.strip()
            for row in problems
            for tag in str(row.get("tags") or "").split(",")
            if tag.strip()
        }
    )

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")
    schema = args.schema

    # handle -> 新 user id
    handle_to_user_id = {handle: args.user_start_id + idx for idx, handle in enumerate(handles)}
    # problem_id (训练内部 0..N-1) -> 数据库 problem.id
    def db_problem_id(raw_pid) -> int:
        return args.problem_start_id + int(raw_pid)

    # 统计每个 handle / problem 的提交与通过数
    user_sub_counts = {h: 0 for h in handles}
    user_ac_counts = {h: 0 for h in handles}
    problem_sub_counts = {int(r["problem_id"]): 0 for r in problems}
    problem_ac_counts = {int(r["problem_id"]): 0 for r in problems}
    for row in interactions:
        handle = str(row["handle"]).strip()
        pid = int(row["problem_id"])
        is_ac = row["verdict"] == "OK"
        if handle in user_sub_counts:
            user_sub_counts[handle] += 1
            if is_ac:
                user_ac_counts[handle] += 1
        if pid in problem_sub_counts:
            problem_sub_counts[pid] += 1
            if is_ac:
                problem_ac_counts[pid] += 1

    statements: list[str] = []

    # 1. user
    user_rows = []
    for handle in handles:
        uid = handle_to_user_id[handle]
        user_rows.append(
            "("
            + ", ".join(
                [
                    str(uid),
                    sql_str("!"),  # 不可用密码，禁止登录
                    "NULL",
                    sql_str(handle),
                    "NULL",
                    sql_str(now_str),
                    sql_str("Regular User"),
                    sql_str("None"),
                    "0",
                    "0",
                    "0",
                    "1",
                ]
            )
            + ")"
        )
    statements.extend(
        make_insert(
            schema,
            "user",
            [
                "id",
                "password",
                "last_login",
                "username",
                "email",
                "create_time",
                "admin_type",
                "problem_permission",
                "is_disabled",
                "is_superuser",
                "is_staff",
                "is_active",
            ],
            user_rows,
            chunk=200,
        )
    )

    # 2. user_profile
    profile_rows = []
    for idx, handle in enumerate(handles):
        profile_id = args.profile_start_id + idx
        uid = handle_to_user_id[handle]
        profile_rows.append(
            "("
            + ", ".join(
                [
                    str(profile_id),
                    sql_str("{}"),
                    "NULL",
                    sql_str("/static/default.jpg"),
                    "NULL",
                    "NULL",
                    "NULL",
                    "NULL",
                    "NULL",
                    "NULL",
                    str(user_ac_counts[handle]),
                    str(user_sub_counts[handle]),
                    str(uid),
                ]
            )
            + ")"
        )
    statements.extend(
        make_insert(
            schema,
            "user_profile",
            [
                "id",
                "accepted",
                "real_name",
                "avatar",
                "blog",
                "mood",
                "github",
                "school",
                "major",
                "language",
                "accepted_number",
                "submission_number",
                "user_id",
            ],
            profile_rows,
            chunk=200,
        )
    )

    # 3. problem_tag
    tag_id_map = {name: args.tag_start_id + idx for idx, name in enumerate(tag_names)}
    tag_rows = [f"({tag_id_map[name]}, {sql_str(name)})" for name in tag_names]
    statements.extend(
        make_insert(schema, "problem_tag", ["id", "name"], tag_rows, chunk=200)
    )

    # 4. problem
    problem_rows = []
    test_rows = []
    problem_tag_rows = []
    next_test_id = args.test_start_id
    next_problem_tag_id = args.problem_tag_start_id
    for row in problems:
        raw_pid = int(row["problem_id"])
        pid = db_problem_id(raw_pid)
        rating = int(row["rating"])
        description = html.escape(str(row["description"] or "")).replace("\n", "<br>")
        samples = pairs_from_tests(row.get("public_tests") or "{}")
        private_pairs = pairs_from_tests(row.get("private_tests") or "{}")
        samples_json = json.dumps(samples, ensure_ascii=False)
        source_text = f"Codeforces:{row.get('contest_id')}{row.get('index')}"
        # 用 Codeforces 的 contestId+index 作为展示 _id，避免与现有题目的数字 _id（如 1001）冲突
        display_id = f"CF{row.get('contest_id')}{row.get('index')}"
        problem_rows.append(
            "("
            + ", ".join(
                [
                    str(pid),
                    sql_str(display_id),
                    "1",
                    sql_str(row.get("title") or f"Problem {pid}"),
                    sql_str(f"<p>{description}</p>"),
                    sql_str(samples_json),
                    sql_str(samples_json),
                    "NULL",
                    sql_str(LANGUAGES_JSON),
                    sql_str(now_str),
                    sql_str(now_str),
                    sql_str(TIME_LIMIT_JSON),
                    sql_str(MEMORY_LIMIT_JSON),
                    "NULL",
                    "NULL",
                    sql_str("ACM"),
                    "1",
                    sql_str(rating_to_difficulty(rating)),
                    sql_str(source_text),
                    str(problem_sub_counts.get(raw_pid, 0)),
                    str(problem_ac_counts.get(raw_pid, 0)),
                    str(args.created_by_id),
                ]
            )
            + ")"
        )
        test_rows.append(
            f"({next_test_id}, {pid}, {sql_str(json.dumps(private_pairs, ensure_ascii=False))})"
        )
        next_test_id += 1
        for tag in [t.strip() for t in str(row.get("tags") or "").split(",") if t.strip()]:
            problem_tag_rows.append(f"({next_problem_tag_id}, {pid}, {tag_id_map[tag]})")
            next_problem_tag_id += 1

    statements.extend(
        make_insert(
            schema,
            "problem",
            [
                "id",
                "_id",
                "is_public",
                "title",
                "description",
                "samples",
                "run_test",
                "hint",
                "languages",
                "create_time",
                "last_update_time",
                "time_limit",
                "memory_limit",
                "Stack_memory_limit",
                "template",
                "mode",
                "visible",
                "difficulty",
                "source",
                "submission_number",
                "accepted_number",
                "created_by_id",
            ],
            problem_rows,
            chunk=200,
        )
    )
    statements.extend(
        make_insert(schema, "problem_test", ["id", "problem_id", "test"], test_rows, chunk=300)
    )
    statements.extend(
        make_insert(
            schema,
            "problem_tags",
            ["id", "problem_id", "problemtag_id"],
            problem_tag_rows,
            chunk=500,
        )
    )

    # 5. submission
    submission_rows = []
    next_submission_id = args.submission_start_id
    for row in interactions:
        handle = str(row["handle"]).strip()
        uid = handle_to_user_id.get(handle)
        if uid is None:
            continue
        raw_pid = int(row["problem_id"])
        status_text = STATUS_MAP.get(row["verdict"], str(row["verdict"]).replace("_", " ").title())
        submission_rows.append(
            "("
            + ", ".join(
                [
                    str(next_submission_id),
                    sql_str(""),
                    sql_str("cpp"),
                    sql_str(format_ts(int(row["timestamp"]))),
                    sql_str(status_text),
                    "NULL",
                    "NULL",
                    str(db_problem_id(raw_pid)),
                    str(uid),
                ]
            )
            + ")"
        )
        next_submission_id += 1
    statements.extend(
        make_insert(
            schema,
            "submission",
            [
                "id",
                "code",
                "language",
                "submit_time",
                "status",
                "result",
                "competition_id",
                "problem_id",
                "user_id",
            ],
            submission_rows,
            chunk=500,
        )
    )

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    header = [
        "-- OJ 推荐系统训练数据导入 SQL（由 pytorch/scripts/export_oj_sql.py 生成）",
        f"-- 题目数: {len(problems)}，用户数: {len(handles)}，交互数: {len(submission_rows)}",
        "-- 字段映射: rating -> difficulty(<=1400:'1', <=1800:'2', >1800:'3')；",
        "--           tags -> problem_tag/problem_tags；public_tests -> samples/run_test；",
        "--           private_tests -> problem_test.test；handle -> user/user_profile；",
        "--           interactions -> submission(code='', language='cpp', verdict -> status)",
        f"-- ID 区间: user {args.user_start_id}~{args.user_start_id + len(handles) - 1}, "
        f"problem {args.problem_start_id}~{args.problem_start_id + len(problems) - 1}, "
        f"submission {args.submission_start_id}~{next_submission_id - 1}",
        "",
    ]
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(header) + "\n")
        for stmt in statements:
            f.write(stmt + "\n\n")

    print(f"[export] SQL 已生成: {output_path}")
    print(
        f"[export] problems={len(problems)}, tags={len(tag_names)}, users={len(handles)}, "
        f"submissions={len(submission_rows)}"
    )

    if args.execute:
        from dotenv import load_dotenv

        load_dotenv(args.env_file)
        import pymysql

        connection = pymysql.connect(
            host=os.environ["MYSQL_HOST"],
            port=int(os.environ.get("MYSQL_PORT", "3306")),
            user=os.environ["MYSQL_USER"],
            password=os.environ["MYSQL_PASSWORD"],
            database=os.environ["MYSQL_DATABASE"],
            charset="utf8mb4",
            autocommit=False,
        )
        try:
            with connection.cursor() as cursor:
                for idx, stmt in enumerate(statements, 1):
                    cursor.execute(stmt)
            connection.commit()
            print(f"[export] 已成功执行 {len(statements)} 条 INSERT 语句并提交事务")
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


if __name__ == "__main__":
    main()
