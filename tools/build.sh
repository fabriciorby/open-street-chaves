#!/usr/bin/env bash
# Build open-street-chaves and (optionally) fetch the original game data.
#
#   tools/build.sh            build, fetch data if missing, run the game
#   tools/build.sh --no-run   only build (and fetch data)
#   tools/build.sh --help
#
# Environment / options:
#   DATA_REPO   git URL of the game data   (default: open-street-chaves-data)
#   DATA_DIR    where the data lives       (default: ./game-data, gitignored)
#   BUILD_DIR   CMake build directory      (default: ./build)
#   BUILD_TYPE  CMake build type           (default: Release)
#   --data DIR  use an existing game folder instead of cloning DATA_REPO
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA_REPO="${DATA_REPO:-https://github.com/fabriciorby/open-street-chaves-data}"
DATA_DIR="${DATA_DIR:-$ROOT/game-data}"
BUILD_DIR="${BUILD_DIR:-$ROOT/build}"
BUILD_TYPE="${BUILD_TYPE:-Release}"
RUN=1
EXTRA_ARGS=()

usage() { sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; exit 0; }

while [ $# -gt 0 ]; do
  case "$1" in
    --no-run) RUN=0 ;;
    --data)   shift; DATA_DIR="${1:?--data needs a folder}"; DATA_REPO="" ;;
    -h|--help) usage ;;
    --) shift; EXTRA_ARGS=("$@"); break ;;
    *) EXTRA_ARGS+=("$1") ;;
  esac
  shift
done

command -v cmake >/dev/null || { echo "cmake not found (need >= 3.24)" >&2; exit 1; }

# 1. game data
if [ ! -f "$DATA_DIR/Chaves.exe" ]; then
  if [ -z "$DATA_REPO" ]; then
    echo "No Chaves.exe in $DATA_DIR" >&2; exit 1
  fi
  command -v git >/dev/null || { echo "git not found" >&2; exit 1; }
  echo ">> cloning game data from $DATA_REPO into $DATA_DIR"
  git clone --depth 1 "$DATA_REPO" "$DATA_DIR"
else
  echo ">> using game data in $DATA_DIR"
fi

# 2. build
echo ">> building ($BUILD_TYPE) in $BUILD_DIR"
cmake -S "$ROOT" -B "$BUILD_DIR" -DCMAKE_BUILD_TYPE="$BUILD_TYPE"
cmake --build "$BUILD_DIR" --parallel

BIN="$BUILD_DIR/open-street-chaves"
[ -x "$BIN" ] || BIN="$BUILD_DIR/$BUILD_TYPE/open-street-chaves.exe"

# 3. run
if [ "$RUN" = 1 ]; then
  exec "$BIN" --data "$DATA_DIR" ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"}
fi
echo ">> done: $BIN --data $DATA_DIR"
