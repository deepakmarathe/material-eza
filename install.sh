#!/usr/bin/env bash
# material-eza — Material Design icons for ls (eza) in your shell.
# One-command install:  curl -fsSL https://raw.githubusercontent.com/deepakmarathe/material-eza/main/install.sh | bash
# Also works from a git checkout, `npx material-eza`, or as the brew-installed `material-eza` bin.
set -euo pipefail

RAW="${MATERIAL_EZA_RAW:-https://raw.githubusercontent.com/deepakmarathe/material-eza/main}"
CONFIG_DIR="$HOME/.config/eza"
FONT_CASK="${MATERIAL_EZA_FONT_CASK:-font-jetbrains-mono-nerd-font}"
ZSHRC="${MATERIAL_EZA_ZSHRC:-$HOME/.zshrc}"
MARK_BEGIN="# >>> material-eza >>>"
MARK_END="# <<< material-eza <<<"

NO_FONT=0 NO_ALIASES=0 UNINSTALL=0
for arg in "$@"; do
  case "$arg" in
    --no-font)    NO_FONT=1 ;;
    --no-aliases) NO_ALIASES=1 ;;
    --uninstall)  UNINSTALL=1 ;;
    -h|--help)
      cat <<EOF
material-eza installer

usage: install.sh [options]
  --no-font      skip Nerd Font check/install (you already have one)
  --no-aliases   install theme only; don't touch ~/.zshrc
  --uninstall    remove theme + zsh block (leaves eza and fonts alone)

env overrides:
  MATERIAL_EZA_FONT_CASK  brew font cask (default: $FONT_CASK)
  MATERIAL_EZA_ZSHRC      rc file to edit (default: ~/.zshrc)
EOF
      exit 0 ;;
    *) echo "unknown option: $arg (see --help)" >&2; exit 3 ;;
  esac
done

say()  { printf '\033[1;36m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33mwarn:\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31merror:\033[0m %s\n' "$*" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }

OS="$(uname -s)"

strip_block() { # remove our managed block from a file, in place
  [ -f "$1" ] || return 0
  awk -v b="$MARK_BEGIN" -v e="$MARK_END" '$0==b{skip=1} !skip{print} $0==e{skip=0}' "$1" > "$1.tmp" \
    && mv "$1.tmp" "$1"
}

# --------------------------------------------------------------------- uninstall
if [ "$UNINSTALL" = 1 ]; then
  rm -f "$CONFIG_DIR/theme.yml"
  [ "$OS" = Darwin ] && rm -f "$HOME/Library/Application Support/eza/theme.yml"
  strip_block "$ZSHRC"
  say "material-eza removed (eza and fonts were left installed). Open a new terminal."
  exit 0
fi

# --------------------------------------------------------------------- 1. font
font_installed() {
  if [ "$OS" = Darwin ]; then
    ls "$HOME/Library/Fonts" /Library/Fonts 2>/dev/null | grep -qi 'nerd' && return 0
    have brew && brew list --cask 2>/dev/null | grep -q 'nerd-font' && return 0
  else
    have fc-list && fc-list 2>/dev/null | grep -qi 'nerd' && return 0
    ls "$HOME/.local/share/fonts" 2>/dev/null | grep -qi 'nerd' && return 0
  fi
  return 1
}

if [ "$NO_FONT" = 0 ]; then
  if font_installed; then
    say "Nerd Font already installed"
  else
    say "Installing Nerd Font (needed to render the icons)"
    if [ "$OS" = Darwin ]; then
      have brew || die "Homebrew not found. Install it (https://brew.sh) or rerun with --no-font after installing a Nerd Font manually from https://www.nerdfonts.com"
      brew install --cask "$FONT_CASK"
    else
      FONT_DIR="$HOME/.local/share/fonts"
      mkdir -p "$FONT_DIR"
      TMPZIP="$(mktemp)"
      curl -fsSL -o "$TMPZIP" \
        "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.zip"
      unzip -oq "$TMPZIP" -d "$FONT_DIR/JetBrainsMonoNerd"
      rm -f "$TMPZIP"
      have fc-cache && fc-cache -f "$FONT_DIR" >/dev/null
    fi
  fi
fi

# --------------------------------------------------------------------- 2. eza
if have eza; then
  say "eza already installed ($(eza --version | sed -n 2p))"
else
  say "Installing eza"
  if [ "$OS" = Darwin ]; then
    have brew || die "Homebrew not found. Install it (https://brew.sh) first."
    brew install eza
  elif have apt-get; then sudo apt-get update -qq && sudo apt-get install -y eza
  elif have dnf;     then sudo dnf install -y eza
  elif have pacman;  then sudo pacman -S --noconfirm eza
  elif have zypper;  then sudo zypper install -y eza
  elif have cargo;   then cargo install eza
  else die "No supported package manager found. Install eza manually: https://github.com/eza-community/eza"
  fi
fi

# --------------------------------------------------------------------- 3. theme
say "Installing Material icon theme -> $CONFIG_DIR/theme.yml"
mkdir -p "$CONFIG_DIR"

# Locate this script's real directory, resolving symlinks (npm/npx install the bin
# as a symlink in node_modules/.bin — dirname of the symlink is the wrong place).
SRC="${BASH_SOURCE[0]:-$0}"
while [ -h "$SRC" ]; do
  DIR="$(cd -P "$(dirname "$SRC")" && pwd)"
  SRC="$(readlink "$SRC")"
  case "$SRC" in /*) ;; *) SRC="$DIR/$SRC" ;; esac
done
SCRIPT_DIR="$(cd -P "$(dirname "$SRC")" 2>/dev/null && pwd || true)"

# Find theme.yml: next to this script (git checkout / npm), in brew's share dir, else download.
STAGED="$(mktemp)"
if   [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/theme.yml" ]; then
  cp "$SCRIPT_DIR/theme.yml" "$STAGED"
elif [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/../share/material-eza/theme.yml" ]; then
  cp "$SCRIPT_DIR/../share/material-eza/theme.yml" "$STAGED"
else
  curl -fsSL -o "$STAGED" "$RAW/theme.yml" \
    || { rm -f "$STAGED"; die "could not download theme.yml from $RAW"; }
fi
grep -q '^extensions:' "$STAGED" || { rm -f "$STAGED"; die "downloaded theme.yml looks invalid, aborting"; }
if [ -f "$CONFIG_DIR/theme.yml" ] && ! cmp -s "$STAGED" "$CONFIG_DIR/theme.yml"; then
  cp "$CONFIG_DIR/theme.yml" "$CONFIG_DIR/theme.yml.bak"
  warn "existing theme.yml backed up to theme.yml.bak"
fi
mv "$STAGED" "$CONFIG_DIR/theme.yml"
chmod 644 "$CONFIG_DIR/theme.yml"

# macOS: eza's default config dir is ~/Library/Application Support/eza, not ~/.config.
# Symlink it so the theme works even in shells that don't export EZA_CONFIG_DIR.
if [ "$OS" = Darwin ]; then
  APPSUP="$HOME/Library/Application Support/eza"
  mkdir -p "$APPSUP"
  ln -sf "$CONFIG_DIR/theme.yml" "$APPSUP/theme.yml"
fi

# --------------------------------------------------------------------- 4. zsh
if [ "$NO_ALIASES" = 0 ]; then
  say "Adding aliases to $ZSHRC"
  touch "$ZSHRC"
  strip_block "$ZSHRC"   # idempotent: replace any previous block
  cat >> "$ZSHRC" <<EOF
$MARK_BEGIN
export EZA_CONFIG_DIR="\$HOME/.config/eza"
alias ls='eza --icons=auto'
alias ll='eza -l --icons=auto --git'
alias la='eza -la --icons=auto --git'
alias lt='eza --tree --icons=auto --level=2'
$MARK_END
EOF
fi

# --------------------------------------------------------------------- verify
EZA_CONFIG_DIR="$CONFIG_DIR" eza --color=always --icons=always -1 "$CONFIG_DIR" >/dev/null \
  || die "eza failed to run with the installed theme"

say "Done. Two final steps:"
echo "  1. Set your terminal font to a Nerd Font (e.g. 'JetBrainsMono Nerd Font')"
echo "     Terminal.app: Settings > Profiles > Font | iTerm2: Settings > Profiles > Text"
echo "  2. Open a new terminal (or: source $ZSHRC) and run: ls"
