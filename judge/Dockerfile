# syntax=docker/dockerfile:1
FROM ubuntu:24.04

# The supplied judger.so is a Linux x86-64 executable.
RUN test "$(dpkg --print-architecture)" = amd64 \
    && apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        ca-certificates libseccomp2 locales \
        gcc g++ libc6-dev libstdc++6 \
        golang-go \
        openjdk-21-jdk-headless \
        python3 python3-venv \
    && locale-gen en_US.UTF-8 \
    && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 \
    VIRTUAL_ENV=/opt/venv \
    PATH="/opt/venv/bin:${PATH}" \
    LANG=en_US.UTF-8 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /opt/judge
COPY requirements.txt ./
RUN python3 -m venv "$VIRTUAL_ENV" \
    && python -m pip install --no-cache-dir -r requirements.txt gunicorn==23.0.0 \
    && python -m pip check

# Check the exact paths used by _judge/languages.py and warm Go's standard library.
RUN /usr/bin/gcc --version \
    && /usr/bin/g++ --version \
    && /usr/bin/javac -version \
    && /usr/bin/java -version \
    && /usr/bin/python3 --version \
    && /usr/bin/go version \
    && GOCACHE=/tmp GOMAXPROCS=1 /usr/bin/go build std

COPY judger.so /root/judger.so
RUN chmod 0777 /root/judger.so
COPY _judge/*.py ./_judge/
COPY app.py Client.py compiler.py service.py until.py ./

# Require a correct answer through the real judge for every supported language.
RUN <<'CHECK'
set -eu
python - <<'PY'
from app import judge_Test

programs = {
    "c": """#include <stdio.h>
int main(void) { int a, b; if (scanf("%d%d", &a, &b) != 2) return 1; printf("%d", a+b); }
""",
    "cpp": """#include <iostream>
int main() { int a, b; std::cin >> a >> b; std::cout << a+b; }
""",
    "go": """package main
import "fmt"
func main() { var a, b int; fmt.Scan(&a, &b); fmt.Println(a+b) }
""",
    "java": """import java.util.Scanner;
public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        System.out.println(in.nextInt() + in.nextInt());
    }
}
""",
    "python": "print(sum(map(int, input().split())))",
}
for language, source in programs.items():
    result = judge_Test(source, 3000, 256 * 1024 * 1024, language,
                        [{"input": "17 25\n", "output": "42"}], test_display=True)
    if result.get("accepted_count") != 1:
        raise SystemExit(f"{language} judge check failed: {result}")
    print(f"{language}: Accepted")
PY
rm -f log
CHECK

EXPOSE 4399
# Compiler.compile changes the process working directory. Serialize requests per worker.
CMD ["gunicorn", "--bind", "0.0.0.0:4399", "--workers", "1", "--worker-class", "sync", "--timeout", "300", "app:app"]
