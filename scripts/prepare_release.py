"""Prepare a stable OAKE release locally. Preview by default, never commit or tag.

python scripts/prepare_release.py 0.1.2 --dry-run
python scripts/prepare_release.py 0.1.2 --date 2026-12-17 --compatible --apply

Use --compatible only after assessing compatibility with the preceding release.
--omit-compatibility drops the old assertion without declaring incompatibility.
Without --doi, the previous release DOI is removed until Zenodo assigns a new
one. The concept DOI is retained. Complete the DOI before building WIDOCO.
"""
import argparse
import datetime as dt
import difflib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[1]
CFF, LOG = "CITATION.cff", "CHANGELOG.md"
CORE = "ontology/core/oake.ttl"
META = "ontology/metadata/oake-metadata.ttl"
DIST = ["dist/oake." + ext for ext in ("ttl", "rdf", "jsonld", "nt", "n3")]
BASE = "https://w3id.org/astrosemantics/oake/"
PAGES = "https://astrosemantics.github.io/oake/"
COMPARE = "https://github.com/astrosemantics/oake/compare/"
VERSION = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"


def once(text, pattern, replacement):
    result, count = re.subn(pattern, lambda _: replacement, text, flags=re.M)
    if count != 1:
        raise ValueError(f"Expected one match, found {count}: {pattern}")
    return result


def prepare(files, args):
    cff, log, core, meta = (files[k] for k in (CFF, LOG, CORE, META))
    data = YAML(typ="safe").load(cff)
    old, new = data["version"], args.version
    if not all(re.fullmatch(VERSION, v) for v in (old, new)):
        raise ValueError("Expected stable versions in X.Y.Z format")
    if tuple(map(int, new.split("."))) <= tuple(map(int, old.split("."))):
        raise ValueError(f"Version must be newer than {old}")
    if args.date < dt.date.fromisoformat(str(data["date-released"])):
        raise ValueError("Release date precedes the current release")
    if args.doi:
        used = {data.get("doi")} | {i["value"] for i in data.get("identifiers", [])}
        if not re.fullmatch(r"10\.5281/zenodo\.[0-9]+", args.doi) or args.doi in used:
            raise ValueError("Supply a distinct Zenodo version DOI, without https://doi.org/")
    cff = once(cff, r"^version:.*$", f'version: "{new}"')
    cff = once(cff, r"^date-released:.*$", f"date-released: {args.date}")
    if "doi" in data:
        cff = once(cff, r"^doi:.*\n", "")
    if args.doi:
        cff = once(cff, r"^identifiers:", f'doi: "{args.doi}"\n\nidentifiers:')

    header = f"## [{new}] - {args.date}"
    log = once(log, r"^## \[Unreleased\]$", "## [Unreleased]\n\n" + header)
    log = once(log, "^" + re.escape(f"[Unreleased]: {COMPARE}v{old}...HEAD") + "$",
               f"[Unreleased]: {COMPARE}v{new}...HEAD\n[{new}]: {COMPARE}v{old}...v{new}")

    for key in (CORE, META):
        files[key] = once(files[key], "^" + re.escape("# OAKE v" + old) + r"(?= )",
                          "# OAKE v" + new)
    core, meta = files[CORE], files[META]
    core = once(core, r"^    owl:versionIRI <[^>]+> ;", f"    owl:versionIRI <{BASE}{new}> ;")
    core = once(core, r"^    owl:priorVersion <[^>]+> ;", f"    owl:priorVersion <{BASE}{old}> ;")
    core = re.sub(r"^    owl:backwardCompatibleWith <[^>]+> ;\n", "", core, flags=re.M)
    compat = f"    owl:backwardCompatibleWith <{BASE}{old}> ;\n" if args.compatible else ""
    core = once(core, r'^    owl:versionInfo "[^"]+" \.$', compat + f'    owl:versionInfo "{new}" .')
    for field in ("omv:version", "pav:version"):
        meta = once(meta, re.escape(f'{field} "{old}"'), f'{field} "{new}"')
    meta = once(meta, r'dcterms:modified "[^"]+"', f'dcterms:modified "{args.date}"')
    citation = f"version {old}. {BASE}{old}"
    meta = once(meta, re.escape(citation), f"version {new}. {BASE}{new}")
    # Update versioned RDF distribution URIs
    for page in ("ttl", "owl", "jsonld", "nt", "n3"):
        prior = f"<{PAGES}{old}/ontology.{page}>"
        target = f"<{PAGES}{new}/ontology.{page}>"

        meta, count = re.subn(re.escape(prior), target, meta)

        if count != 2:
            raise ValueError(
                f"Expected two distribution references for {page}, found {count}"
            )
    files.update({CORE: core, META: meta, CFF: cff, LOG: log})


def run(root, *command, python_executable=None):
    result = subprocess.run([python_executable or sys.executable, "-B", *command], cwd=root,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if result.returncode:
        raise ValueError(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version")
    parser.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today())
    parser.add_argument("--doi", help="New Zenodo version DOI, if already available")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="Write verified changes locally")
    mode.add_argument("--dry-run", action="store_true", help="Preview only (default)")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--compatible", action="store_true")
    choice.add_argument("--omit-compatibility", action="store_true")
    args = parser.parse_args()
    if args.apply and not (args.compatible or args.omit_compatibility):
        parser.error("Choose --compatible or --omit-compatibility before applying")
    if not args.doi:
        print("Pending Zenodo DOI: removing the old version DOI. WIDOCO must wait.")
    if not args.compatible:
        print("No backward compatibility assertion in the proposed release.")
    paths = [CFF, LOG, CORE, META, *DIST]
    before = {}
    for name in paths:
        path = ROOT / name
        if path.resolve() != path:
            raise ValueError(f"Refusing a symbolic link: {name}")
        before[name] = path.read_bytes()
    text = {p: before[p].decode().replace("\r\n", "\n") for p in paths[:4]}
    proposed = text.copy()
    prepare(proposed, args)
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for name in ("scripts/build_distributions.py", "tests/test_version_consistency.py",
                     "tests/test_distribution_sync.py", "shapes/test_metadata_shacl.py",
                     "shapes/oake-metadata-shapes.ttl"):
            (stage / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, stage / name)
        for name, value in proposed.items():
            dest = stage / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            newline = "\r\n" if b"\r\n" in before[name] else "\n"
            dest.write_bytes(value.replace("\n", newline).encode())
        run(stage, "-c", "from cffconvert import Citation; from pathlib import Path; "
            "Citation(cffstr=Path('CITATION.cff').read_text(encoding='utf-8')).validate()",
            python_executable=os.environ.get("OAKE_CITATION_PYTHON"))
        run(stage, "scripts/build_distributions.py")
        run(stage, "tests/test_version_consistency.py")
        run(stage, "tests/test_distribution_sync.py")
        run(stage, "shapes/test_metadata_shacl.py")
        after = {p: (stage / p).read_bytes() for p in paths}
    for name in proposed:
        sys.stdout.writelines(difflib.unified_diff(
            text[name].splitlines(True), proposed[name].splitlines(True), name, name))
    for name in DIST:
        print(f"{name}: rebuilt and verified ({len(after[name])} bytes)")
    print("Review the release notes in CHANGELOG.md before publication.")
    if not args.apply:
        print("Dry run complete. No repository files changed.")
        return
    written = []
    try:
        for name in paths:
            path = ROOT / name
            if path.read_bytes() != before[name]:
                raise ValueError(f"File changed during preparation: {name}")
            written.append(name)
            path.write_bytes(after[name])
    except BaseException:
        for name in reversed(written):
            (ROOT / name).write_bytes(before[name])
        raise
    print("Prepared locally. No commit, tag or publication created.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Release preparation failed: {error}")
