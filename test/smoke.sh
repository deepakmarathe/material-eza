#!/usr/bin/env bash
# Smoke test: eza + theme.yml must render the exact Material glyphs we generated.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$TMP/cfg" "$TMP/fx/components" "$TMP/fx/src" "$TMP/fx/tests"
cp "$ROOT/theme.yml" "$TMP/cfg/theme.yml"
touch "$TMP/fx/main.py" "$TMP/fx/app.ts" "$TMP/fx/notes.md" "$TMP/fx/photo.png" \
      "$TMP/fx/data.json" "$TMP/fx/Dockerfile" "$TMP/fx/package.json" "$TMP/fx/README.md"

EZA_CONFIG_DIR="$TMP/cfg" eza --icons=always --color=always -1 "$TMP/fx" > "$TMP/out.txt"

python3 - "$TMP/out.txt" "$ROOT/scripts/glyphnames.json" <<'EOF'
import json, re, sys
out = open(sys.argv[1], encoding="utf-8").read()
g = json.load(open(sys.argv[2]))
plain = re.sub(r"\x1b\[[0-9;]*m", "", out)
icons = {}
for line in plain.splitlines():
    line = line.strip()
    if line:
        icons[line[2:]] = line[0]

expect = {
    "main.py": "md-language_python",
    "app.ts": "md-language_typescript",
    "notes.md": "md-language_markdown",
    "photo.png": "md-image",
    "data.json": "md-code_json",
    "Dockerfile": "md-docker",
    "package.json": "md-npm",
    "README.md": "md-book_open_variant",
    "components": "md-puzzle",
    "src": "md-folder_pound",
    "tests": "md-test_tube",
}
fails = []
for name, glyph in expect.items():
    want = g[glyph]["char"]
    got = icons.get(name)
    if got != want:
        fails.append(f"{name}: want {glyph} U+{ord(want):05X}, got {got!r} U+{ord(got):05X}" if got else f"{name}: missing from output")
assert not fails, "SMOKE TEST FAILED:\n  " + "\n  ".join(fails)
print(f"OK — {len(expect)} icons verified against Nerd Fonts codepoints")
EOF
