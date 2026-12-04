#!/usr/bin/env bash
# Optional deployment recipe; NOT tested here. Trusted fixtures only.
# Build a dedicated, reviewed image with required compiler/interpreter installed.
# Supply a locally available immutable digest and a local curated input directory.
set -euo pipefail
image=${1:?local image digest required}; src=${2:?curated input directory required}; shift 2
[[ "$image" =~ @sha256:[a-f0-9]{64}$ ]] || { echo 'immutable image digest required' >&2; exit 2; }
command -v podman >/dev/null || { echo 'rootless Podman required' >&2; exit 2; }
[[ $(id -u) -ne 0 ]] || { echo 'refusing root execution' >&2; exit 2; }
# No fallback. Verify rootless, seccomp and cgroup limits independently before use.
[[ $(podman info --format '{{.Host.Security.Rootless}}') == true ]] || exit 2
exec timeout --kill-after=2 30 podman run --rm --pull=never --network=none --read-only --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=64 --memory=512m --memory-swap=512m --cpus=1 --user=65534:65534 --tmpfs /tmp:rw,noexec,nosuid,nodev,size=64m --tmpfs /work:rw,nosuid,nodev,size=64m -v "$(realpath "$src"):/input:ro,Z" -w /work "$image" "$@"
