"""Product hygiene guard enforcing PRODUCT_LAYOUT.md (c20-product-hygiene)."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_ROOT_ENTRIES = (
    "skills",
    "objectives",
    "prompts",
    "context-policy",
    "knowledge",
    "simulations",
    "test-context-project",
    "acceptance_evidence",
    "runs",
    "handoffs",
    "plans",
    "chain.json",
    "workspace.seif.json",
    "seif.yaml",
    ".seif",
    ".seif-pointer.json",
    "AGENTS.md",
    "SEIF.md",
    "CLAUDE.md",
    "GEMINI.md",
    "BOOT.md",
    "SESSION_PROTOCOL.md",
    "PROJECT_PROTOCOL.md",
)

FORBIDDEN_HOST_PATTERNS = {
    "volumes_dockerdata": re.compile(r"/workspace"),
    "users_person": re.compile(r"/Users/[A-Za-z0-9._-]+"),
    "home_ubuntu": re.compile(r"/home/ubuntu"),
    "air_m1": re.compile(r"\bconsumer-node\b", re.IGNORECASE),
    "seif_prod_arm": re.compile(r"\bproduction-node\b"),
    "codex_work": re.compile(r"\.codex-work"),
    "tailnet_hostname": re.compile(
        r"(?<=[a-z0-9])\.ts\.net\b",
        re.IGNORECASE,
    ),
    "cgnat_address": re.compile(
        r"(?<![0-9.])100\.(?:6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\.[0-9]{1,3}\.[0-9]{1,3}\b"
    ),
}

CHECKED_ROOT_FILES = (".gitignore", "requirements-dev.in", "requirements-dev.txt")
CHECKED_DIRS = ("spec", "glossary", "compatibility", "orientation", "tests")
TEXT_EXTS = {".md", ".json", ".yaml", ".yml", ".py", ".txt", ".toml", ".in"}


def _scan_root_for_workshop(root: Path) -> list[str]:
    present = [name for name in FORBIDDEN_ROOT_ENTRIES if (root / name).exists()]
    for pattern in ("*_PLAN.md", "HANDBACK_*.md"):
        for path in sorted(root.glob(pattern)):
            if path.name not in present:
                present.append(path.name)
    return present


def _scan_file_for_hosts(path: Path) -> list[str]:
    hits: list[str] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    for lineno, line in enumerate(text.splitlines(), 1):
        sanitized_line = line.replace("100.64.0.0/10", "")
        for pat_name, rx in FORBIDDEN_HOST_PATTERNS.items():
            for match in rx.finditer(sanitized_line):
                if pat_name == "users_person" and "alice" in match.group(0).lower() and "C:/Users/" in line:
                    continue
                hits.append(f"{path.name}:{lineno} [{pat_name}] {line.strip()[:120]}")
    return hits


def test_root_contains_no_workshop_entries() -> None:
    present = _scan_root_for_workshop(ROOT)
    assert not present, f"Workshop entries must not live at repo root: {present}"


def test_repo_contains_no_host_references() -> None:
    violations: list[str] = []
    for rel in CHECKED_ROOT_FILES:
        path = ROOT / rel
        if path.is_file():
            violations.extend(_scan_file_for_hosts(path))
    for rel_dir in CHECKED_DIRS:
        base = ROOT / rel_dir
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix not in TEXT_EXTS:
                continue
            if path.name == "test_product_layout.py" or "__pycache__" in path.parts:
                continue
            violations.extend(_scan_file_for_hosts(path))
    assert not violations, "Host references found in repository:\n" + "\n".join(violations)


def test_guard_rejects_workshop_root_and_host_refs(tmp_path: Path) -> None:
    (tmp_path / "simulations").mkdir()
    assert "simulations" in _scan_root_for_workshop(tmp_path)

    bad_cfg = tmp_path / ".gitignore"
    bad_cfg.write_text("# saved in /workspace/local\n", encoding="utf-8")
    hits = _scan_file_for_hosts(bad_cfg)
    assert hits and "volumes_dockerdata" in hits[0]

    bad_net = tmp_path / "net.md"
    bad_net.write_text("url: https://node.node.example.invalid\nip: 100.93.186.89\n", encoding="utf-8")
    net_hits = _scan_file_for_hosts(bad_net)
    assert any("tailnet_hostname" in h for h in net_hits)
    assert any("cgnat_address" in h for h in net_hits)

    ok_net = tmp_path / "ok.md"
    ok_net.write_text("cidr: 100.64.0.0/10\nsuffix: node.example.invalid\n", encoding="utf-8")
    assert _scan_file_for_hosts(ok_net) == []
