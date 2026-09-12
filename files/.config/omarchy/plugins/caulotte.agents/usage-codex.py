"""Compatibility wrapper for Omarchy's Codex usage collector.

Codex CLI 0.151.0 renamed the `untrusted` approval mode to `never`.
"""
from pathlib import Path

source_path = Path("/usr/share/omarchy/bin/omarchy-agent-usage-codex")
source = source_path.read_text(encoding="utf-8")
source = source.replace(
    '[codex, "-s", "read-only", "-a", "untrusted", "app-server"]',
    '[codex, "-s", "read-only", "-a", "never", "app-server"]',
)
exec(compile(source, str(source_path), "exec"))
