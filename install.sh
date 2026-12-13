#!/bin/sh
set -eu

REPO_URL="${PRISMMLX_REPO_URL:-https://github.com/tudor-22/PrismMLX.git}"
INSTALL_DIR="${PRISMMLX_HOME:-$HOME/.prismmlx}"
VENV_DIR="$INSTALL_DIR/.venv"
BIN_DIR="${PRISMMLX_BIN_DIR:-$HOME/.local/bin}"

need() {
    command -v "$1" >/dev/null 2>&1 || {
        printf 'PrismMLX installer requires %s\n' "$1" >&2
        exit 1
    }
}

persist_path() {
    shell_name="${SHELL##*/}"
    marker="# PrismMLX CLI"
    case "$shell_name" in
        zsh)
            rc_file="${ZDOTDIR:-$HOME}/.zshrc"
            path_line="export PATH=\"$BIN_DIR:\$PATH\""
            ;;
        bash)
            if [ -f "$HOME/.bash_profile" ]; then
                rc_file="$HOME/.bash_profile"
            elif [ -f "$HOME/.bashrc" ]; then
                rc_file="$HOME/.bashrc"
            else
                rc_file="$HOME/.bash_profile"
            fi
            path_line="export PATH=\"$BIN_DIR:\$PATH\""
            ;;
        fish)
            rc_file="${XDG_CONFIG_HOME:-$HOME/.config}/fish/config.fish"
            path_line="fish_add_path \"$BIN_DIR\""
            ;;
        *)
            rc_file="$HOME/.profile"
            path_line="export PATH=\"$BIN_DIR:\$PATH\""
            ;;
    esac

    if [ -f "$rc_file" ] && grep -Fq "$marker" "$rc_file"; then
        printf 'PATH entry already saved in %s\n' "$rc_file"
    elif [ -f "$rc_file" ] && grep -Fq "$BIN_DIR" "$rc_file"; then
        printf 'PATH entry already present in %s\n' "$rc_file"
    else
        mkdir -p "$(dirname "$rc_file")"
        printf '\n%s\n%s\n' "$marker" "$path_line" >> "$rc_file"
        printf 'PATH entry saved in %s\n' "$rc_file"
    fi
}

if [ "$(uname -s)" != "Darwin" ] || [ "$(uname -m)" != "arm64" ]; then
    printf 'PrismMLX currently requires macOS on Apple silicon.\n' >&2
    exit 1
fi

need curl
need git
need grep

printf '\n==> Installing uv\n'
if ! command -v uv >/dev/null 2>&1; then
    curl -LsSf https://astral.sh/uv/install.sh | sh
fi
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
need uv

printf '\n==> Installing PrismMLX inference engine\n'
if [ -n "${PRISMMLX_SOURCE_DIR:-}" ]; then
    SOURCE_DIR="$PRISMMLX_SOURCE_DIR"
elif [ -d "$INSTALL_DIR/.git" ]; then
    if [ -n "$(git -C "$INSTALL_DIR" status --porcelain)" ]; then
        backup_name="prismmlx-installer-$(date -u +%Y%m%dT%H%M%SZ)"
        printf 'Backing up local checkout changes as Git stash: %s\n' "$backup_name"
        git -C "$INSTALL_DIR" stash push --include-untracked -m "$backup_name"
        printf 'Recover the backup with: git -C "%s" stash list\n' "$INSTALL_DIR"
    fi
    git -C "$INSTALL_DIR" pull --ff-only
    SOURCE_DIR="$INSTALL_DIR"
else
    if [ -e "$INSTALL_DIR" ]; then
        printf 'Install directory already exists and is not a PrismMLX checkout: %s\n' "$INSTALL_DIR" >&2
        exit 1
    fi
    GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 "$REPO_URL" "$INSTALL_DIR"
    SOURCE_DIR="$INSTALL_DIR"
fi

printf '\n==> Creating Python 3.12 environment\n'
uv python install 3.12
uv venv --clear --python 3.12 "$VENV_DIR"
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
    uv pip install --python "$VENV_DIR/bin/python" "$SOURCE_DIR"

mkdir -p "$BIN_DIR"
ln -sf "$VENV_DIR/bin/prism-mlx" "$BIN_DIR/prism-mlx"
persist_path
PATH="$BIN_DIR:$PATH"
export PATH

printf '\nPrismMLX installation complete.\n\n'
printf 'Open a new terminal, then run:\n'
printf '  prism-mlx serve mlx-community/LFM3-1.7B-OptiQ-4bit \\\n'
printf '    --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \\\n'
printf '    --host 127.0.0.1 --port 8000 \\\n'
printf '    --served-model-name prism-mlx/lfm3 \\\n'
printf '    --compile-conv --optimized-attention --table-rope --upstream-long\n'
