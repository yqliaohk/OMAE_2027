#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd)"

MPIEXEC="${MPIEXEC:-mpirun}"
NPROCS="${NPROCS:-15}"
PYTHON="${PYTHON:-python}"
INPUT_DIR="${INPUT_DIR:-$PROJECT_DIR/input}"
OUTPUT_DIR="${OUTPUT_DIR:-$SCRIPT_DIR/output_slsqp}"

cd "$SCRIPT_DIR"
"$MPIEXEC" -np "$NPROCS" "$PYTHON" opt_agg_disp_multi_slsqp.py \
    --optimizer slsqp \
    --input "$INPUT_DIR/" \
    --output "$OUTPUT_DIR" \
    "$@"