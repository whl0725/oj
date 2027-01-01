#!/usr/bin/env bash
# 每日全流程（cron 调用）；加 --mock 参数可在无外网环境用模拟数据跑通
set -e
cd "$(dirname "$0")/.."

MOCK_ARG=""
if [ "$1" = "--mock" ]; then
  MOCK_ARG="--mock"
fi

python pipelines/01_fetch_submissions.py $MOCK_ARG
python pipelines/02_build_problems.py $MOCK_ARG
python pipelines/03_join_interactions.py
python pipelines/04_build_samples.py
python pipelines/05_train.py
python pipelines/06_export_vectors.py

echo "daily pipeline finished. start service with: python service/main.py"
