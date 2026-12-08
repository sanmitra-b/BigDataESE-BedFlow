#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export JAVA_HOME="${JAVA_HOME:-/usr/lib/jvm/java-8-openjdk-amd64}"
export PATH="$JAVA_HOME/bin:$PATH"
export PYSPARK_PYTHON="$PWD/.venv/bin/python"
export SPARK_LOCAL_IP=127.0.0.1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p logs
.venv/bin/python -m src.pipeline 2>&1 | tee logs/pipeline.log
