#!/usr/bin/env bash
# Cross-platform wrapper for Package-ReleaseArchive.ps1 (Linux/macOS).
# Usage: ./package-release-archive.sh <version> [extra ps1 args...]
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 <version> [extra PowerShell args...]" >&2
  exit 1
fi

VERSION="$1"
shift || true

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PS1="$SCRIPT_DIR/Package-ReleaseArchive.ps1"

if ! command -v pwsh >/dev/null 2>&1; then
  echo "PowerShell Core (pwsh) is required on Linux/macOS." >&2
  echo "Install: https://learn.microsoft.com/powershell/scripting/install/installing-powershell" >&2
  exit 1
fi

pwsh -NoProfile -File "$PS1" -Version "$VERSION" -Force "$@"
