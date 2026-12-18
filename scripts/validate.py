#!/usr/bin/env python3
"""Validate the organization .github repository without network access."""

from __future__ import annotations

import json
import re
import sys
import urllib.parse
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML is required. Run: python -m pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)


ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []
YAML_CACHE: dict[Path, object] = {}

REQUIRED_FILES = [
    "README.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "SUPPORT.md",
    "CODEOWNERS",
    "profile/README.md",
    "docs/maintenance-plan.md",
    ".github/FUNDING.yml",
    ".github/pull_request_template.md",
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/feature_request.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/workflows/validate.yml",
    "workflow-templates/rust-project.yml",
    "workflow-templates/rust-project.properties.json",
    "actions/rust-setup/action.yml",
    "actions/rust-lint/action.yml",
    "actions/rust-test/action.yml",
    "actions/rust-doc/action.yml",
    "actions/rust-bench/action.yml",
    "scripts/validate.py",
]

LEGACY_FILES = [
    "FUNDING.yml",
    "ISSUE_TEMPLATE/bug_report.md",
    "ISSUE_TEMPLATE/feature_request.md",
    "ISSUE_TEMPLATE/config.yml",
    "PULL_REQUEST_TEMPLATE/pull_request.md",
    "workflows/ci.yml",
    "workflows/benchmark.yml",
    "workflows/release.yml",
    "SECURITY/policy.md",
    "SECURITY/policy-en.md",
    "SECURITY/policy-ru.md",
]

BANNED_TEXT = [
    "security@example.com",
    "[... Continue",
    "README_ZH.md",
    "discord.gg/osynicite",
    "<!-- Placeholder -->",
    "@organization/",
    "\u00f0\u0178",
    "\u00c3\u00a9",
    "\u00e2\u20ac\u201d",
    "\u00d0\u0178",
    "\ufffd",
]

EMOJI_PATTERN = re.compile(r"[\U0001f300-\U0001faff\u2600-\u27bf]")
MARKDOWN_LINK = re.compile(r"!?\[[^\]\n]*\]\(([^)\n]+)\)")
EMPTY_OR_SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def report(message: str) -> None:
    ERRORS.append(message)


def load_yaml(path: Path) -> object:
    if path in YAML_CACHE:
        return YAML_CACHE[path]
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        report(f"{rel(path)}: invalid YAML: {exc}")
        data = None
    YAML_CACHE[path] = data
    return data


def repository_files() -> list[Path]:
    return sorted(
        path
        for path in ROOT.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(ROOT).parts
    )


def strip_code(text: str) -> str:
    text = re.sub(r"(?ms)^[ \t]*```.*?^[ \t]*```[ \t]*$", "", text)
    return re.sub(r"`[^`\n]*`", "", text)


def check_layout() -> None:
    for name in REQUIRED_FILES:
        if not (ROOT / name).is_file():
            report(f"missing required file: {name}")
    for name in LEGACY_FILES:
        if (ROOT / name).exists():
            report(f"legacy path should not exist: {name}")


def check_json() -> None:
    for path in repository_files():
        if path.suffix == ".json":
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                report(f"{rel(path)}: invalid JSON: {exc}")


def check_yaml() -> None:
    for path in repository_files():
        if path.suffix in {".yml", ".yaml"}:
            data = load_yaml(path)
            if not isinstance(data, dict):
                report(f"{rel(path)}: top-level YAML value must be a mapping")


def check_markdown_links() -> None:
    for path in repository_files():
        if path.suffix.lower() != ".md":
            continue
        text = strip_code(path.read_text(encoding="utf-8"))
        for match in MARKDOWN_LINK.finditer(text):
            target = match.group(1).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            target = target.split(" '", 1)[0].split(' "', 1)[0]
            if not target or target.startswith("#") or EMPTY_OR_SCHEME.match(target):
                continue
            local = urllib.parse.unquote(target.split("#", 1)[0].split("?", 1)[0])
            if not local:
                continue
            candidate = (ROOT / local.lstrip("/")) if local.startswith("/") else (path.parent / local)
            if not candidate.resolve().is_relative_to(ROOT):
                report(f"{rel(path)}: link escapes repository: {target}")
            elif not candidate.exists():
                report(f"{rel(path)}: broken local link: {target}")


def check_banned_text() -> None:
    for path in repository_files():
        if path == Path(__file__).resolve():
            continue
        if path.suffix.lower() not in {".md", ".yml", ".yaml", ".json", ".py", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        for marker in BANNED_TEXT:
            if marker in text:
                report(f"{rel(path)}: forbidden legacy or placeholder text found")
        if path.suffix.lower() in {".md", ".yml", ".yaml"} and EMOJI_PATTERN.search(text):
            report(f"{rel(path)}: decorative emoji found in maintained text")


def check_funding() -> None:
    path = ROOT / ".github/FUNDING.yml"
    data = load_yaml(path)
    if not isinstance(data, dict):
        return
    allowed = {"github", "patreon", "open_collective", "ko_fi", "tidelift", "community_bridge", "liberapay", "issuehunt", "lfx_crowdfunding", "polar", "buy_me_a_coffee", "thanks_dev", "custom"}
    for key in data:
        if key not in allowed:
            report(f"{rel(path)}: unsupported funding key: {key}")
    github = data.get("github")
    if not isinstance(github, list) or not github or not all(isinstance(item, str) and item for item in github):
        report(f"{rel(path)}: github must be a non-empty list of account names")
    custom = data.get("custom")
    if custom is not None and (not isinstance(custom, list) or not all(isinstance(item, str) for item in custom)):
        report(f"{rel(path)}: custom must be a list of URLs")


def check_codeowners() -> None:
    path = ROOT / "CODEOWNERS"
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split()
        if len(parts) < 2 or not all(owner.startswith("@") for owner in parts[1:]):
            report(f"CODEOWNERS:{number}: expected a pattern followed by GitHub @owners")


def check_issue_forms() -> None:
    templates = ROOT / ".github/ISSUE_TEMPLATE"
    allowed_types = {"markdown", "textarea", "input", "dropdown", "checkboxes"}
    for path in sorted(templates.glob("*.yml")):
        if path.name == "config.yml":
            continue
        data = load_yaml(path)
        if not isinstance(data, dict):
            continue
        for key in ("name", "description", "body"):
            if key not in data:
                report(f"{rel(path)}: issue form missing {key}")
        if not isinstance(data.get("name"), str) or not data.get("name", "").strip():
            report(f"{rel(path)}: issue form name must be a non-empty string")
        if not isinstance(data.get("description"), str) or not data.get("description", "").strip():
            report(f"{rel(path)}: issue form description must be a non-empty string")
        if not isinstance(data.get("title"), str) or not data.get("title", "").strip():
            report(f"{rel(path)}: issue form title should be a non-empty prefix")
        labels = data.get("labels")
        if labels is not None and (not isinstance(labels, list) or not all(isinstance(label, str) for label in labels)):
            report(f"{rel(path)}: labels must be a list of strings")
        body = data.get("body")
        if not isinstance(body, list) or not body:
            report(f"{rel(path)}: issue form body must be a non-empty list")
            continue
        seen_ids: set[str] = set()
        for index, field in enumerate(body):
            if not isinstance(field, dict):
                report(f"{rel(path)}: body[{index}] must be a mapping")
                continue
            field_type = field.get("type")
            if field_type not in allowed_types:
                report(f"{rel(path)}: body[{index}] has unsupported type: {field_type}")
            attributes = field.get("attributes")
            if not isinstance(attributes, dict):
                report(f"{rel(path)}: body[{index}] missing attributes mapping")
                continue
            if field_type == "markdown":
                if not isinstance(attributes.get("value"), str) or not attributes["value"].strip():
                    report(f"{rel(path)}: body[{index}] markdown field needs a value")
                continue
            field_id = field.get("id")
            if not isinstance(field_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", field_id):
                report(f"{rel(path)}: body[{index}] needs a simple string id")
            elif field_id in seen_ids:
                report(f"{rel(path)}: duplicate field id: {field_id}")
            else:
                seen_ids.add(field_id)
            if not isinstance(attributes.get("label"), str) or not attributes["label"].strip():
                report(f"{rel(path)}: body[{index}] needs a label")
            validations = field.get("validations")
            if validations is not None:
                if not isinstance(validations, dict):
                    report(f"{rel(path)}: body[{index}] validations must be a mapping")
                elif "required" in validations and not isinstance(validations["required"], bool):
                    report(f"{rel(path)}: body[{index}] required must be a boolean")
            if field_type == "dropdown" and not attributes.get("options"):
                report(f"{rel(path)}: dropdown body[{index}] needs options")
            if field_type == "checkboxes" and not isinstance(attributes.get("options"), list):
                report(f"{rel(path)}: checkboxes body[{index}] needs options")

    config = load_yaml(templates / "config.yml")
    if not isinstance(config, dict):
        return
    if not isinstance(config.get("blank_issues_enabled"), bool):
        report(".github/ISSUE_TEMPLATE/config.yml: blank_issues_enabled must be boolean")
    links = config.get("contact_links")
    if not isinstance(links, list) or not links:
        report(".github/ISSUE_TEMPLATE/config.yml: contact_links must be a non-empty list")
    else:
        for index, link in enumerate(links):
            if not isinstance(link, dict):
                report(f"issue config contact_links[{index}] must be a mapping")
                continue
            for key in ("name", "url", "about"):
                if not isinstance(link.get(key), str) or not link[key].strip():
                    report(f"issue config contact_links[{index}] missing {key}")
            if isinstance(link.get("url"), str) and not link["url"].startswith("https://"):
                report(f"issue config contact_links[{index}] must use https")


def check_local_action_reference(uses: str, where: str) -> None:
    if uses.startswith("./"):
        report(f"{where}: local action reference will not resolve across repositories: {uses}")
        return
    match = re.match(r"^Osynicite/\.github/actions/([^/@]+)@", uses)
    if match and not (ROOT / "actions" / match.group(1) / "action.yml").is_file():
        report(f"{where}: referenced organization action does not exist: {uses}")


def check_steps(steps: object, where: str, composite: bool = False) -> None:
    if not isinstance(steps, list) or not steps:
        report(f"{where}: steps must be a non-empty list")
        return
    for index, step in enumerate(steps):
        if not isinstance(step, dict):
            report(f"{where}: step {index} must be a mapping")
            continue
        if "uses" in step:
            if not isinstance(step["uses"], str) or not step["uses"].strip():
                report(f"{where}: step {index} uses must be a non-empty string")
            else:
                check_local_action_reference(step["uses"], where)
        elif "run" in step:
            if not isinstance(step["run"], str) or not step["run"].strip():
                report(f"{where}: step {index} run must be non-empty")
            if composite and not isinstance(step.get("shell"), str):
                report(f"{where}: composite run step {index} needs shell")
        else:
            report(f"{where}: step {index} needs uses or run")


def check_actions() -> None:
    for path in sorted((ROOT / "actions").glob("*/action.yml")):
        data = load_yaml(path)
        if not isinstance(data, dict):
            continue
        for key in ("name", "description", "runs"):
            if key not in data:
                report(f"{rel(path)}: composite action missing {key}")
        runs = data.get("runs")
        if not isinstance(runs, dict):
            continue
        if runs.get("using") != "composite":
            report(f"{rel(path)}: runs.using must be composite")
        check_steps(runs.get("steps"), rel(path), composite=True)


def check_workflow_content(data: dict[str, object], where: str, require_permissions: bool) -> None:
    if "on" not in data and True not in data:
        report(f"{where}: workflow missing on trigger")
    if not isinstance(data.get("name"), str) or not data.get("name", "").strip():
        report(f"{where}: workflow needs a name")
    if "description" in data and where.startswith("workflow-templates/"):
        report(f"{where}: description belongs in the properties JSON, not the workflow")
    jobs = data.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        report(f"{where}: workflow needs a non-empty jobs mapping")
        return
    if require_permissions:
        permissions = data.get("permissions")
        if not isinstance(permissions, dict) or permissions.get("contents") != "read":
            report(f"{where}: workflow should declare permissions.contents: read")
    for job_id, job in jobs.items():
        if not isinstance(job, dict):
            report(f"{where}: job {job_id} must be a mapping")
            continue
        if "runs-on" not in job and "uses" not in job:
            report(f"{where}: job {job_id} missing runs-on or uses")
        if "uses" in job and isinstance(job["uses"], str):
            check_local_action_reference(job["uses"], f"{where} job {job_id}")
        if "steps" in job:
            check_steps(job["steps"], f"{where} job {job_id}")


def check_workflows() -> None:
    workflow_dir = ROOT / ".github/workflows"
    for path in sorted(workflow_dir.glob("*.yml")):
        data = load_yaml(path)
        if isinstance(data, dict):
            check_workflow_content(data, rel(path), require_permissions=True)
    for path in sorted((ROOT / "workflow-templates").glob("*.yml")):
        data = load_yaml(path)
        if isinstance(data, dict):
            check_workflow_content(data, rel(path), require_permissions=False)


def check_workflow_template_metadata() -> None:
    templates = ROOT / "workflow-templates"
    for path in sorted(templates.glob("*.properties.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            report(f"{rel(path)}: metadata must be an object")
            continue
        for key in ("name", "description"):
            if not isinstance(data.get(key), str) or not data.get(key, "").strip():
                report(f"{rel(path)}: metadata missing {key}")
        workflow = path.with_name(path.name.replace(".properties.json", ".yml"))
        if not workflow.is_file():
            report(f"{rel(path)}: matching workflow file is missing: {workflow.name}")
        icon = data.get("iconName")
        if icon is not None:
            if not isinstance(icon, str) or not icon.strip():
                report(f"{rel(path)}: iconName must be a non-empty string")
            elif icon.startswith("octicon "):
                if not icon[len("octicon "):].strip():
                    report(f"{rel(path)}: octicon iconName is empty")
            elif not (templates / f"{icon}.svg").is_file():
                report(f"{rel(path)}: iconName must be an octicon or an SVG in workflow-templates/")
        categories = data.get("categories")
        if categories is not None:
            if not isinstance(categories, list) or not categories or not all(isinstance(item, str) and item for item in categories):
                report(f"{rel(path)}: categories must be a non-empty list of strings")
        patterns = data.get("filePatterns")
        if patterns is not None:
            if not isinstance(patterns, list) or not patterns or not all(isinstance(item, str) for item in patterns):
                report(f"{rel(path)}: filePatterns must be a non-empty list of regex strings")
            else:
                for pattern in patterns:
                    try:
                        re.compile(pattern)
                    except re.error as exc:
                        report(f"{rel(path)}: invalid filePatterns regex {pattern!r}: {exc}")


def check_workflow_false_local_actions() -> None:
    for path in repository_files():
        if path.suffix not in {".yml", ".yaml"}:
            continue
        text = path.read_text(encoding="utf-8")
        if re.search(r"uses:\s*['\"]?\./\.github/actions/", text):
            report(f"{rel(path)}: local ./.github/actions reference is not reusable across repositories")


def main() -> int:
    check_layout()
    check_json()
    check_yaml()
    check_markdown_links()
    check_banned_text()
    check_funding()
    check_codeowners()
    check_issue_forms()
    check_actions()
    check_workflows()
    check_workflow_template_metadata()
    check_workflow_false_local_actions()

    if ERRORS:
        print(f"Validation failed with {len(ERRORS)} error(s):", file=sys.stderr)
        for error in ERRORS:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(f"Repository validation passed ({len(repository_files())} files checked).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
