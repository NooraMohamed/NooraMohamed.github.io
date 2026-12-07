# Usage: source env.sh   (from the "Expaliner video" folder)
D="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
export PATH="$D/.tools/node/bin:$D/.tools/venv/bin:$D/.tools:$PATH"
export HYPERFRAMES_FFMPEG_PATH="$D/.tools/ffmpeg"
export HYPERFRAMES_FFPROBE_PATH="$D/.tools/ffprobe"
