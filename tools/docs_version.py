"""Regenerate shared documentation release labels from docs/version.json."""
import argparse
from html import unescape
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"
SIDEBAR = re.compile(r'(<aside\b[^>]*\bid="doc-side"[^>]*>\s*)<div class="side-kicker"(?: data-tripol-version="sidebar")?>[^<]*</div>')
CRUMB = re.compile(r'(<div class="crumb">(?:(?!</div>)[\s\S])*?/\s*)<span(?: data-tripol-version="published")?>\d+\.\d+(?:\.\d+)?(?: development)?</span>(?=\s*</div>)')
SLOT = re.compile(r'(<([a-z][a-z0-9]*)\b[^>]*\bdata-tripol-version="(published|development|sidebar)"[^>]*>)[^<]*(</\2>)')
LINK = re.compile(r'(data-tripol-release-link="([^"]+)"\s+href=")https://github\.com/tripollang/Tripol/blob/v[^/]+/[^"]+(")')
CACHE = re.compile(r'(src="[^"]*/docs\.js)(?:\?[^"]*)?"')
CLI_BLOCK = re.compile(r'<code\b[^>]*\bdata-tripol-cli="([^"]+)"[^>]*>(.*?)</code>', re.S)
OLD_REPOSITORY = re.compile(r'https://(?:github\.com/Tripollas/Tripol|api\.github\.com/repos/Tripollas/Tripol|tripollas\.github\.io/Tripol)\b')
CLI_DIALECTS = {
    "published": ("tripol", {"nano", "balanced", "turbo", "debug"}),
    "development": ("tripc", {"compact", "balanced", "fast", "debug"}),
}

def load_versions(root=ROOT):
    versions = json.loads((root / "docs/version.json").read_text(encoding="utf-8"))
    if not {"published", "development"} <= set(versions) <= {"published", "development", "historical", "browser_catalog"} or any(not isinstance(v, str) or not re.fullmatch(VERSION, v) for v in versions.values()):
        raise ValueError("Expected published and development semantic versions")
    if tuple(map(int, versions["development"].split("."))) < tuple(map(int, versions["published"].split("."))):
        raise ValueError("Development version precedes published release")
    return versions

def normalize(text, versions, cache_revision="docs-version-r1", sidebar_release=None):
    published = versions["published"]
    values = dict(versions, sidebar="TRIPOL / " + (sidebar_release or published))
    text = SIDEBAR.sub(lambda m: m[1] + '<div class="side-kicker" data-tripol-version="sidebar">' + values["sidebar"] + '</div>', text)
    text = CRUMB.sub(lambda m: m[1] + '<span data-tripol-version="published">' + published + '</span>', text)
    text = SLOT.sub(lambda m: m[1] + values[m[3]] + m[4], text)
    text = LINK.sub(lambda m: m[1] + "https://github.com/tripollang/Tripol/blob/v" + published + "/" + m[2] + m[3], text)
    text = re.sub(r'(data-tripol-release-tag="true"\s+href=")https://github\.com/tripollang/Tripol/releases/tag/v[^"]+(")', lambda m: m[1] + "https://github.com/tripollang/Tripol/releases/tag/v" + published + m[2], text)
    return CACHE.sub(lambda m: m[1] + "?v=" + cache_revision + '"', text)

def validate_page(text):
    issues = []
    if len(SIDEBAR.findall(text)) != 1 or text.count('data-tripol-version="sidebar"') != 1:
        issues.append("missing or duplicate shared sidebar")
    if not re.search(r'<div class="crumb">[\s\S]*?</div>', text):
        issues.append("missing breadcrumb")
    if re.search(r'<div class="crumb">[\s\S]*?/\s*<span>\d+\.\d+(?:\.\d+)?(?: development)?</span>\s*</div>', text):
        issues.append("unmanaged version breadcrumb")
    return issues

def review_issues(text, versions):
    issues = []
    for kind, version in re.findall(r'data-tripol-reviewed-(release|development)="([^"]+)"', text):
        expected = versions["published" if kind == "release" else "development"]
        if version != expected:
            issues.append(f"Review technical content for {kind} {expected} before changing its reviewed-version marker")
    return issues

def cli_issues(text):
    issues = []
    for dialect, block in CLI_BLOCK.findall(text):
        if dialect not in CLI_DIALECTS:
            issues.append(f"Unknown CLI version marker {dialect}")
            continue
        command, profiles = CLI_DIALECTS[dialect]
        for line in unescape(block).splitlines():
            invocation = re.match(r'\s*(?:(?:\./|\.\\)?)(tripol|tripc)(?:\.exe)?(?=\s|$)', line)
            if not invocation:
                continue
            if invocation[1] != command:
                issues.append(f"Use {command} in {dialect} examples: {line}")
            profile = re.search(r'(?:^|\s)--profile(?:\s+|=)(\S+)', line)
            if profile and profile[1] not in profiles:
                issues.append(f"Unknown {dialect} profile {profile[1]}")
    return issues

CURRENT_CLI_GUIDES = {"docs/inicio.html", "docs/build.html", "docs/update.html", "docs/errors.html", "docs/discord.html", "docs/graphics.html", "docs/learn-hello.html", "docs/learn-modules.html"}
LEGACY_CLI = re.compile(r'\btripol(?:\.exe)?\s+(?:--[\w-]+|(?:build|run|check|test|fmt|libs|docs|bench|new|compile-report|pkg|update|learn|fix|explain|discord-run)\b)')
def current_cli_issues(text):
    return ["Use tripc rather than the legacy executable: " + match.group(0) for match in LEGACY_CLI.finditer(text)]

OBSOLETE_BRANDING = re.compile(r"\b(?:QUANTUM(?: X)?|ECLIPSE|DISCORD REVOLUTION|Infinity syntax|Nova collections)\b", re.I)
def branding_issues(text):
    # Only user-facing content, not historic fragment IDs or cache keys.
    visible = unescape(re.sub(r"<[^>]*>", " ", text))
    return ["Obsolete documentation branding: " + match.group(0) for match in OBSOLETE_BRANDING.finditer(visible)]

def repository_issues(text):
    return ["Replace the obsolete repository URL with the official tripollang URL"] if OLD_REPOSITORY.search(text) else []

def pinned_download_issues(text, published):
    tags = re.findall(r'github\.com/tripollang/Tripol/(?:releases/download|archive/refs/tags)/v(\d+\.\d+\.\d+)', text)
    if not tags or any(tag != published for tag in tags):
        return [f"Pinned download links must match {published}; verify assets and SHA-256 before updating"]
    return []

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    versions = load_versions()
    changed, problems = [], []
    paths = sorted((ROOT / "docs").rglob("*.html"))
    if not paths:
        raise SystemExit("No documentation pages found")
    catalog_text = (ROOT / "playground/library-catalog-v031.js").read_text(encoding="utf-8")
    catalog = json.loads(re.search(r"root\.TripolCandidateLibraries=(\[.*\]);\}\)", catalog_text, re.S)[1])
    current_pages = {"docs/index.html", "docs/inicio.html", "docs/language.html", "docs/build.html", "docs/discord.html", "docs/errors.html", "docs/website.html", "docs/open-core.html", "docs/public-release.html", "docs/genesis.html", "docs/update.html", "docs/learn.html", "docs/learn-hello.html", "docs/learn-variables.html", "docs/learn-types.html", "docs/learn-operators.html", "docs/learn-conditions.html", "docs/learn-loops.html", "docs/learn-functions.html", "docs/learn-arrays.html", "docs/learn-lists.html", "docs/learn-strings.html", "docs/learn-structs.html", "docs/learn-exceptions.html", "docs/learn-memory.html", "docs/learn-modules.html"}
    current_api_pages = {"docs/libraries-v031.html"}
    for module in catalog:
        name = module["name"]
        rel = "docs/libraries/" + ("discord-v031" if name == "discord" else name) + ".html"
        current_api_pages.add(rel)
        expected = {(entry.get("receiver", "") + "." if entry.get("receiver") else "") + entry["name"] for entry in module["functions"] + module["methods"]}
        ref_text = (ROOT / rel).read_text(encoding="utf-8")
        actual = re.findall(r'<section class="function-card" id="([^"]+)"', ref_text)
        if len(actual) != len(expected) or set(actual) != expected:
            problems.append(rel + ": function reference does not match published catalog")
    native_entries = {"files": 80, "process": 47, "system": 27, "crypto": 32, "regex": 23, "json": 57, "network": 50, "web": 99}
    native_pages = {"docs/" + name + ("-r3.html" if name == "web" else "-r2.html") for name in native_entries}
    current_pages.update(current_api_pages | native_pages | {"docs/libraries-v032.html"})
    # Preserve the reviewed compatibility catalog while validating the expanded native references.
    for name, count in native_entries.items():
        suffix = "-r3.html" if name == "web" else "-r2.html"
        ref_text = (ROOT / "docs" / (name + suffix)).read_text(encoding="utf-8")
        archived = (ROOT / "preview" / (name + suffix)).read_text(encoding="utf-8")
        cards = re.findall(r'<section class="function-card" id="([^"]+)"', ref_text)
        sigs = lambda body: sorted(unescape(sig) for sig in re.findall(r'data-copy="(func [^"]+)"', body))
        ids = re.findall(r'\bid="([^"]+)"', ref_text)
        if len(cards) != count or len(set(cards)) != count or sigs(ref_text) != sigs(archived) or len(ids) != len(set(ids)):
            problems.append(name + ": native reference inventory or anchors differ")
        categories = re.findall(r'<section class="library-api-category" aria-labelledby="([^"]+)"', ref_text)
        if not categories or any(category not in ids for category in categories):
            problems.append(name + ": native category headings missing")
    new_catalog = (ROOT / "docs/libraries-v032.html").read_text(encoding="utf-8")
    if len(re.findall(r'class="reference-card library-card"', new_catalog)) != len(catalog):
        problems.append("Current standard library catalog must contain all modules")
    for path in paths:
        text = path.read_bytes().decode("utf-8")
        rel = path.relative_to(ROOT).as_posix()
        is_current = rel in current_pages or rel.startswith('docs/learn-')
        page_versions = dict(versions)
        if "historical" in versions and not is_current:
            page_versions["published"] = versions["historical"]
        if rel == "docs/libraries-v031.html":
            page_versions["published"] = versions["browser_catalog"]
        updated = normalize(text, page_versions, "official-v032-r4", sidebar_release=versions["published"])
        if updated != text:
            changed.append(str(path.relative_to(ROOT)))
            if not args.check:
                path.write_bytes(updated.encode("utf-8"))
        # Lessons and the archived browser catalog retain their explicitly reviewed browser release.
        review_versions = dict(page_versions)
        if rel.startswith("docs/learn-") or rel == "docs/libraries-v031.html":
            review_versions["published"] = versions["browser_catalog"]
            review_versions["development"] = versions["browser_catalog"]
        issues = validate_page(updated) + review_issues(updated, review_versions) + cli_issues(updated) + repository_issues(updated)
        if is_current or rel in CURRENT_CLI_GUIDES:
            issues += current_cli_issues(updated)
        if is_current:
            issues += branding_issues(updated)
        problems.extend(f"{path.relative_to(ROOT)}: {issue}" for issue in issues)
    home = ROOT / "index.html"
    original = home.read_bytes().decode("utf-8")
    updated = normalize(original, versions)
    if original != updated:
        changed.append("index.html")
        if not args.check:
            home.write_bytes(updated.encode("utf-8"))
    if updated.count('data-tripol-version="published"') != 2:
        problems.append("index.html: missing shared release labels")
    issues = review_issues(updated, versions) + pinned_download_issues(updated, versions["published"]) + repository_issues(updated)
    problems.extend("index.html: " + issue for issue in issues)
    for name in ("install.sh", "install.ps1"):
        installer = (ROOT / name).read_text(encoding="utf-8")
        problems.extend(name + ": " + issue for issue in pinned_download_issues(installer, versions["published"]) + repository_issues(installer))
        if not re.search(r"[0-9a-f]{64}", installer):
            problems.append(name + ": missing SHA-256 pin")
    js = (ROOT / "docs/docs.js").read_text(encoding="utf-8")
    # Every public library has a real expandable menu with matching category anchors.
    navigation = json.loads(re.search(r"const LIBRARY_CATEGORY_NAV=(\{[^\n]+\});", js)[1])
    for block in re.findall(r"Object\.assign\(LIBRARY_CATEGORY_NAV,(\{[^\n]+\})\);", js):
        navigation.update(json.loads(block))
    names = {module["name"] for module in catalog}
    levels = json.loads(re.search(r"const LIBRARY_LEVELS=(\[[^\n]+\]);", js)[1])
    ordered = [name for level in levels for name in level["names"]]
    if len(ordered) != len(names) or set(ordered) != names:
        problems.append("Library sidebar inventory must match the public module catalog")
    if not names <= set(navigation):
        problems.append("Missing library dropdowns: " + ", ".join(sorted(names - set(navigation))))
    manifest = json.loads((ROOT / "tools/library-sections-v032.json").read_text(encoding="utf-8"))
    category_total = 0
    for module in catalog:
        name = module["name"]
        if name in native_entries:
            rel = "docs/" + name + ("-r3.html" if name == "web" else "-r2.html")
            expected = native_entries[name]
        else:
            rel = "docs/libraries/" + ("discord-v031" if name == "discord" else name) + ".html"
            expected = len(module["functions"]) + len(module["methods"])
        body = (ROOT / rel).read_text(encoding="utf-8")
        sections = navigation.get(name, [])
        category_total += len(sections)
        ids = [section["id"] for section in sections]
        actual = re.findall(r'<section class="library-api-category" aria-labelledby="([^"]+)"', body)
        if not ids or len(ids) != len(set(ids)) or ids != actual or sum(s["count"] for s in sections) != expected:
            problems.append(name + ": dropdown categories or API totals do not match the reference")
        for section in sections:
            if not section["en"] or not section["es"] or not re.search(r'<h2 id="' + re.escape(section["id"]) + r'">', body):
                problems.append(name + ": missing translated category or heading " + section["id"])
        if name in manifest:
            blocks = re.split(r'<section class="library-api-category" aria-labelledby="([^"]+)">', body)
            cards_by_category = {blocks[i]: re.findall(r'<section class="function-card" id="([^"]+)"', blocks[i+1]) for i in range(1, len(blocks), 2)}
            for group in manifest[name]:
                if cards_by_category.get(group["id"]) != group["ids"]:
                    problems.append(name + ": category function inventory mismatch: " + group["id"])
    print(f"Checked dropdowns for {len(names)} libraries and {category_total} categories")
    # Derive inventory from the reviewed browser catalog and the released native references.
    inventory = json.loads((ROOT / "docs/library-inventory-v032.json").read_text(encoding="utf-8"))
    derived = []
    for module in catalog:
        name = module["name"]
        if name in native_entries:
            rel = "docs/" + name + ("-r3.html" if name == "web" else "-r2.html")
            body = (ROOT / rel).read_text(encoding="utf-8")
            members = re.findall(r'<section class="function-card" id="([^"]+)"', body)
            functions = sum("." not in member for member in members)
            methods = len(members) - functions
            signatures = len(re.findall(r'data-copy="func ', body))
        else:
            functions, methods = len(module["functions"]), len(module["methods"])
            signatures = sum(len([line for line in entry["signature"].splitlines() if line.strip()]) for entry in module["functions"] + module["methods"])
        derived.append(dict(name=name, functions=functions, methods=methods, signatures=signatures))
    totals = {key: sum(module[key] for module in derived) for key in ("functions", "methods", "signatures")}
    totals.update(libraries=len(derived), entries=totals["functions"] + totals["methods"])
    if inventory != dict(release=versions["published"], **totals, modules=derived):
        problems.append("Native library inventory differs from the reference")
    sidebar_counts = json.loads(re.search(r"const LIBRARY_COUNTS=(\{[^\n]+\});", js)[1])
    for block in re.findall(r"Object\.assign\(LIBRARY_COUNTS,(\{[^\n]+\})\);", js):
        sidebar_counts.update(json.loads(block))
    expected_counts = {module["name"]: module["functions"] + module["methods"] for module in derived}
    if sidebar_counts != expected_counts:
        problems.append("Sidebar library counters differ from the native inventory")
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    home_modules = json.loads(re.search(r"const modules = (\[[^\n]+\]);", app)[1])
    if {m["name"]: m["count"] for m in home_modules} != expected_counts:
        problems.append("Homepage library counters differ from the native inventory")
    for rel in ("docs/index.html", "docs/libraries-v032.html"):
        body = (ROOT / rel).read_text(encoding="utf-8")
        labels = re.findall(r'<strong data-library-count="([^"]+)" data-es="([^"]+)">([^<]+)</strong>', body)
        displayed = {key: int(en.replace(",", "")) for key, es, en in labels}
        displayed_es = {key: int(es.replace(".", "")) for key, es, en in labels}
        if len(labels) != len(totals) or displayed != totals or displayed_es != totals:
            problems.append(rel + ": library counters differ from the native inventory")
    print(f"Native inventory: {totals['libraries']} libraries, {totals['functions']} functions, {totals['methods']} methods, {totals['signatures']} signatures")

    lessons = json.loads(re.search(r"const LEARN_LESSONS=(\[[^\n]+\]);", js)[1])
    lesson_files = [item["file"] for item in lessons]
    if len(lesson_files) != len(set(lesson_files)) or [item["num"] for item in lessons] != list(range(1, len(lessons) + 1)):
        problems.append("Learning navigation must have unique pages and consecutive lesson numbers")
    course = (ROOT / "docs/learn.html").read_text(encoding="utf-8")
    search = json.loads(re.search(r"const DOC_SEARCH = (\[.*\]);", (ROOT / "docs/search-data.js").read_text(encoding="utf-8"), re.S)[1])
    total = len(lessons)
    for item in lessons:
        file, num = item["file"], item["num"]
        lesson = ROOT / "docs" / file
        if not lesson.is_file():
            problems.append("Missing learning page: " + file)
            continue
        content = lesson.read_text(encoding="utf-8")
        if f"LESSON {num:02d} OF {total}" not in content or f"LECCIÓN {num:02d} DE {total}" not in content:
            problems.append("Incorrect lesson progress: " + file)
        if f'href="{file}"' not in course or not any(entry["url"] == file for entry in search):
            problems.append("Missing course or search link: " + file)
        if re.search(r"Available in TRIPOL 0\.[0-2]\d development|try/catch/finally/throw are native features not yet supported by web", content):
            problems.append("Obsolete learning content: " + file)
    if re.search(r"\.side-kicker[^\n]*textContent\s*=", js) or re.search(r"\bcrumb\.textContent\s*=", js):
        problems.append("docs.js must not override generated version labels")
    for path in changed:
        print(("OUT OF DATE: " if args.check else "UPDATED: ") + path)
    for issue in problems:
        print("ERROR: " + issue)
    print(f"Checked {len(paths)} documentation pages; published {versions['published']}; development {versions['development']}")
    return int(bool(problems or (args.check and changed)))

if __name__ == "__main__":
    raise SystemExit(main())
