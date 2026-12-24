#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""最大子段和（backend/test/14）判题机接口联调脚本。

只依赖标准库：构造 payload -> POST 到判题机 -> 打印 Judged 结果并与预期比对。

用法示例：
    python judge_smoke_test.py                     # 正确解，期望 15/15 Accepted
    python judge_smoke_test.py --mode wa           # int 溢出解，期望 10/15
    python judge_smoke_test.py --mode tle          # O(n^2) 解，期望大数据超时
    python judge_smoke_test.py --mode mle          # 大数据超内存，期望 13/15
    python judge_smoke_test.py --url http://127.0.0.1:4399 --token adfohaowe
    python judge_smoke_test.py --max-cases 3 --dry-run
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_JSON = os.path.join(HERE, "2.json")

# ---------------------------------------------------------------- 源码 ----
# 正确解：O(n) Kadane，long long 累加，天然避开 int 溢出用例
SRC_AC = r"""
#include <cstdio>
int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    long long x, cur, best;
    scanf("%lld", &x);
    cur = best = x;
    for (int i = 1; i < n; ++i) {
        scanf("%lld", &x);
        cur = (cur < 0) ? x : cur + x;   // 累加为负就重新开段
        if (cur > best) best = cur;
    }
    printf("%lld\n", best);
    return 0;
}
"""

# 错解 1：内部用 long long 算对，但答案按 int 输出 -> 大数据被截断
SRC_WA = r"""
#include <cstdio>
int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    long long x, cur, best;
    scanf("%lld", &x);
    cur = best = x;
    for (int i = 1; i < n; ++i) {
        scanf("%lld", &x);
        cur = (cur < 0) ? x : cur + x;
        if (cur > best) best = cur;
    }
    printf("%d\n", (int)best);           // 截断成 32 位
    return 0;
}
"""

# 错解 2：朴素 O(n^2) 枚举所有子段 -> 大数据超时
SRC_TLE = r"""
#include <cstdio>
#include <vector>
int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    std::vector<int> a(n);
    for (int i = 0; i < n; ++i) scanf("%d", &a[i]);
    long long best = a[0];
    for (int i = 0; i < n; ++i) {
        long long s = 0;
        for (int j = i; j < n; ++j) {
            s += a[j];
            if (s > best) best = s;
        }
    }
    printf("%lld\n", best);
    return 0;
}
"""

# 错解 3：答案算对，但大数据额外吃 400MB -> 超内存
SRC_MLE = r"""
#include <cstdio>
#include <vector>
int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    std::vector<int> a(n);
    for (int i = 0; i < n; ++i) scanf("%d", &a[i]);
    long long cur = a[0], best = a[0];
    for (int i = 1; i < n; ++i) {
        cur = (cur < 0) ? a[i] : cur + a[i];
        if (cur > best) best = cur;
    }
    if (n >= 100000) {
        std::vector<long long> hog(50ull * 1024 * 1024, 1);  // 400MB > 128MB 上限
        if (hog[n] == 42 && hog.size() == 0) printf("no");
    }
    printf("%lld\n", best);
    return 0;
}
"""

MODES = {
    "ac":  (SRC_AC,  {"accepted": 15, "accepted_range": (15, 15), "must_status": {}}),
    "wa":  (SRC_WA,  {"accepted": 10, "accepted_range": (10, 10),
                      "must_status": {8: "Wrong Answer", 9: "Wrong Answer", 11: "Wrong Answer",
                                      12: "Wrong Answer", 14: "Wrong Answer"}}),
    "tle": (SRC_TLE, {"accepted": 13, "accepted_range": (12, 13),
                      "must_status": {12: "Time Limit Exceeded", 13: "Time Limit Exceeded"}}),
    "mle": (SRC_MLE, {"accepted": 13, "accepted_range": (13, 13),
                      "must_status": {12: "Memory Limit Exceeded", 13: "Memory Limit Exceeded"}}),
}


def load_tests(limit=None):
    with open(TEST_JSON, encoding="utf-8") as f:
        tests = json.load(f)
    if limit:
        tests = tests[:limit]
    return tests


def build_payload(mode, args, tests):
    src, _ = MODES[mode]
    return {
        "src": src,
        "language": args.language,
        "max_cpu_time": args.max_cpu_time,   # 毫秒
        "max_memory": args.max_memory,       # 字节
        "test_display": 1,                   # 让返回里带上每个用例的明细
        "test": tests,                       # 直接取 2.json 的 {"input","output"} 数组
    }


def post(url, token, payload, timeout):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "judgertoken": token},
        method="POST",
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", "replace")
            return resp.status, body, time.time() - t0
    except urllib.error.HTTPError as e:      # 400/401/402/500/501 都是 JSON 错误体
        return e.code, e.read().decode("utf-8", "replace"), time.time() - t0


def main():
    ap = argparse.ArgumentParser(description="最大子段和判题机联调")
    ap.add_argument("--url", default=os.environ.get("JUDGE_URL", "http://localhost:5000"))
    ap.add_argument("--token", default=os.environ.get("JUDGE_TOKEN", "123456"))
    ap.add_argument("--mode", default="ac", choices=sorted(MODES))
    ap.add_argument("--language", default="cpp", help="判题机支持 c/cpp/java/python，其它值会走 golang")
    ap.add_argument("--max-cpu-time", type=int, default=1000, help="毫秒")
    ap.add_argument("--max-memory", type=int, default=128000000, help="字节，默认约 122MB")
    ap.add_argument("--max-cases", type=int, default=0, help="只取前 N 组用例（0=全部 15 组）")
    ap.add_argument("--timeout", type=float, default=120.0, help="HTTP 超时秒数")
    ap.add_argument("--dry-run", action="store_true", help="只构造 payload，不发请求")
    ap.add_argument("--save-payload", default="", help="把 payload 存成文件，便于 curl -d @payload.json 复现")
    args = ap.parse_args()

    tests = load_tests(args.max_cases or None)
    payload = build_payload(args.mode, args, tests)
    size = len(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    _, exp = MODES[args.mode]

    print(f"mode={args.mode} language={args.language} cases={len(tests)} "
          f"payload={size / 1024 / 1024:.2f}MB max_cpu_time={args.max_cpu_time}ms "
          f"max_memory={args.max_memory}B({args.max_memory / 1024 / 1024:.0f}MB)")
    if args.save_payload:
        with open(args.save_payload, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        print(f"payload 已保存到 {args.save_payload}")
    if args.dry_run:
        print("dry-run: 未发送请求")
        return 0

    status, body, cost = post(args.url, args.token, payload, args.timeout)
    print(f"HTTP {status}  耗时 {cost:.2f}s")
    try:
        data = json.loads(body)
    except ValueError:
        print("响应不是 JSON：", body[:500])
        return 1
    if status != 200:
        print("判题机返回错误：", json.dumps(data, ensure_ascii=False)[:500])
        print("提示：501=token 不对，502=请求体缺失/格式错，400=编译错误，500=系统错误")
        return 1

    cases = data.get("test_cases") or []
    print(f"Accepted {data.get('accepted_count')}/{data.get('total_count')}  "
          f"total_time={data.get('total_time', 0)}  max_memory={data.get('max_memory', 0):.1f}MB")
    for c in cases:
        print(f"  #{c.get('test_case'):>3}  {c.get('status', ''):<22} "
              f"{c.get('time_cost', 0):>8}ms  {c.get('memory_cost', 0):>7.2f}MB")

    ok = exp["accepted_range"][0] <= data.get("accepted_count", -1) <= exp["accepted_range"][1]
    by_id = {int(c["test_case"]): c["status"] for c in cases if "test_case" in c}
    for cid, want in exp["must_status"].items():
        got = by_id.get(cid)
        if got != want:
            ok = False
            print(f"  [不符预期] 用例 {cid} 期望 {want}，实际 {got}")
    print("结果符合预期" if ok else "结果与预期不一致")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
