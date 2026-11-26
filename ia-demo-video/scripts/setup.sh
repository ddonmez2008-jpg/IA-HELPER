#!/bin/sh
# One-time setup for /ia-demo-video. Safe to re-run; it skips what is already there.
#   sh setup.sh            -> Python deps, Inter font, brag + Hyperframes skills
#   sh setup.sh --no-skills -> skip brag/Hyperframes
# brag (MIT, latent-spaces/brag) and HyperFrames (Apache-2.0, heygen-com/hyperframes) are fetched
# from their own GitHub repos at run time and keep their own licences; they are not copied into this repo.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SKILLS_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"

echo "== Python packages"
python3 -m pip install --quiet --break-system-packages skia-python faster-whisper numpy pillow 2>/dev/null \
  || python3 -m pip install --quiet skia-python faster-whisper numpy pillow
python3 -c "import skia" 2>/dev/null || {
  echo "skia needs libEGL/libGL: trying apt"; (apt-get install -y -q libegl1 libgl1 >/dev/null 2>&1 || true); }

echo "== Tools"
for t in ffmpeg ffprobe pdftoppm; do command -v $t >/dev/null || echo "missing: $t (install ffmpeg / poppler-utils)"; done

echo "== Inter font (SIL OFL 1.1)"
if [ ! -f "$HERE/fonts/Inter-Regular.otf" ] && [ ! -f /usr/share/fonts/opentype/inter/Inter-Regular.otf ]; then
  mkdir -p "$HERE/fonts" /tmp/inter_dl
  curl -sSL -o /tmp/inter_dl/inter.zip https://github.com/rsms/inter/releases/download/v4.0/Inter-4.0.zip
  (cd /tmp/inter_dl && unzip -o -q inter.zip)
  find /tmp/inter_dl -path '*otf*' -name 'Inter*.otf' -exec cp {} "$HERE/fonts/" \;
fi

if [ "$1" != "--no-skills" ]; then
  echo "== brag + Hyperframes skills -> $SKILLS_DIR"
  mkdir -p "$SKILLS_DIR"
  if [ ! -d "$SKILLS_DIR/brag" ]; then
    rm -rf /tmp/brag_src && git clone --depth 1 -q https://github.com/latent-spaces/brag /tmp/brag_src
    for s in brag brag-slim; do [ -d "/tmp/brag_src/skills/$s" ] && cp -R "/tmp/brag_src/skills/$s" "$SKILLS_DIR/$s"; done
  fi
  if [ ! -d "$SKILLS_DIR/hyperframes" ]; then
    rm -rf /tmp/hf_src && GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 -q --filter=blob:none --sparse https://github.com/heygen-com/hyperframes /tmp/hf_src \
      && git -C /tmp/hf_src sparse-checkout set skills
    if [ -d /tmp/hf_src/skills ]; then
      for d in /tmp/hf_src/skills/*/; do n=$(basename "$d"); [ -d "$SKILLS_DIR/$n" ] || cp -R "$d" "$SKILLS_DIR/$n"; done
    fi
  fi
  command -v node >/dev/null || echo "note: Hyperframes needs Node.js 22+ (npx hyperframes ...)"
fi
echo "== done"
