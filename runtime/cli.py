"""User-facing NOAH launcher; no model downloads, credentials or memory migration."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugin"


def release_files():
    """Verify the release manifest and return the exact files to package."""
    version = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Invalid native release version")
    manifest = ROOT / "docs/release" / ("noah-v" + version + ".sha256")
    files = {}
    for line in manifest.read_text().splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  \./(.+)", line)
        if not match:
            raise ValueError("Malformed release manifest")
        digest, name = match.groups()
        path = PLUGIN / name
        if name in files or not path.resolve().is_relative_to(PLUGIN.resolve()) or not path.is_file():
            raise ValueError("Invalid release path: " + name)
        if path.is_symlink():
            raise ValueError("Unexpected symlink: " + name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Checksum mismatch: " + name)
        files[name] = path
    actual = {p.relative_to(PLUGIN).as_posix() for p in PLUGIN.rglob("*")
              if p.is_file() and "__pycache__" not in p.parts and not p.name.endswith(".pyc")}
    if set(files) != actual:
        raise ValueError("Manifest does not cover the plugin source")
    return version, files


def doctor():
    version, files = release_files()
    print("Python:", sys.version.split()[0])
    print("Native plugin:", version, "—", len(files), "verified files")
    print("Checkout:", ROOT)
    print("Ollama:", "installed (server/model not checked)" if shutil.which("ollama") else "not on PATH (optional)")
    print("Claude plugin host: manual installation required")
    print("Manual chat mode: available; requires a separate chat session")
    for name in ("NOAHMemory", "NOAHStandaloneMemory"):
        print(name + ":", "exists" if (Path.home() / name).is_dir() else "not initialized")
    return 0


def status(store=None):
    from .engine import MEM
    paths = [Path(store).expanduser()] if store else [Path.home() / n for n in ("NOAHMemory", "NOAHStandaloneMemory")]
    bad = False
    for path in paths:
        if not path.is_dir():
            print(str(path) + ": not initialized")
            bad = bad or bool(store) or path.exists()
            continue
        result = MEM.cmd_verify(str(path.resolve()))
        print(str(path) + ": " + ("integrity OK" if result["ok"] else "integrity FAILED"))
        print("  Ledgers:", len(result["ledgers"]), "| Records:", sum(x["records"] for x in result["ledgers"].values()))
        bad = bad or not result["ok"]
    return int(bad)


def package(out=None):
    version, files = release_files()
    dest = Path(out).expanduser() if out else Path.cwd() / ("noah-v" + version + ".plugin")
    dest = dest.resolve()
    if dest.is_relative_to(PLUGIN.resolve()):
        raise ValueError("Keep package outside the plugin source directory")
    # Exclusive creation: never replace an existing package.
    created = False
    try:
        with dest.open("xb") as handle:
            created = True
            with zipfile.ZipFile(handle, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for name, path in sorted(files.items()):
                    archive.write(path, name)
    except Exception:
        if created:
            dest.unlink()
        raise
    print("Verified plugin package:", dest)
    print("Upload it in a Claude environment supporting plugins; follow docs/INSTALL.md for native checks.")
    return 0


def install():
    release_files()
    bindir = Path(os.environ.get("NOAH_BIN_DIR", str(Path.home() / ".local/bin"))).expanduser().absolute()
    bindir.mkdir(parents=True, exist_ok=True)
    target, link = ROOT / "scripts/noah", bindir / "noah"
    if link.is_symlink() and link.resolve() == target:
        print("NOAH already linked.")
    else:
        if link.exists() or link.is_symlink():
            raise ValueError("Refusing to replace existing command: " + str(link))
        if not os.access(target, os.X_OK):
            raise ValueError("Launcher is not executable; run chmod +x scripts/noah")
        link.symlink_to(target)
    print("Installed:", link)
    print("Keep this checkout at its current location.")
    if str(bindir) not in os.environ.get("PATH", "").split(os.pathsep):
        print("For this shell: export PATH=" + shlex.quote(str(bindir)) + ':"$PATH"')
        print("For future shells, add the same line to your shell startup file yourself.")
    print("Next:", shlex.quote(str(link)), "setup")
    return 0


def choose(prompt, choices):
    answer = input(prompt).strip()
    if answer not in choices:
        raise ValueError("Choose one of: " + ", ".join(choices))
    return answer


def setup():
    doctor()
    if not sys.stdin.isatty():
        raise ValueError("Setup requires an interactive terminal; see noah --help")
    choice = choose("Choose workflow: [1] ChatGPT/Claude manual [2] Ollama [3] native Claude: ", ("1", "2", "3"))
    if choice == "3":
        return package()
    if choice == "2":
        print("Install and start a local Ollama model separately; noah does not download one.")
        print("Use ollama list to find its exact name.")
    print("Run 'noah run' to start a supervised assignment; memory defaults to ~/NOAHStandaloneMemory.")
    return 0


def forwarded(module, args):
    code = "import sys, runpy; sys.path.insert(0, sys.argv.pop(1)); runpy.run_module(sys.argv.pop(1), run_name='__main__', alter_sys=True)"
    return subprocess.call([sys.executable, "-c", code, str(ROOT), module, *args])


def wizard():
    if not sys.stdin.isatty():
        raise ValueError("Use noah run --help for a noninteractive invocation")
    project = input("Project ID (e.g. village-game): ").strip()
    brief = Path(input("Path to task brief: ").strip()).expanduser()
    if not brief.is_file():
        raise ValueError("Brief file not found")
    mode = choose("Backend: [1] Manual chat [2] Local Ollama: ", ("1", "2"))
    model = ["--manual"] if mode == "1" else ["--model", input("Exact installed model name: ").strip(), "--num-ctx", "4096"]
    out = Path.home() / "noah-runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    # The underlying runner validates project IDs and output directories.
    print("Proposal output:", out)
    return forwarded("runtime.noah", ["run", *model, "--project", project, "--brief", str(brief),
                     "--mode", "full", "--store", str(Path.home() / "NOAHStandaloneMemory"), "--out", str(out)])


def main(argv=None):
    if sys.version_info < (3, 9):
        print("NOAH requires Python 3.9+", file=sys.stderr)
        return 2
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        if args and args[0] == "bridge":
            return forwarded("runtime.bridge", args[1:])
        if args and args[0] in ("run", "learn", "approve-general", "prepare-exam", "exam", "verify-learn", "progress", "prepare-assessment", "assess", "practice-learn"):
            return wizard() if args == ["run"] else forwarded("runtime.noah", args)
        parser = argparse.ArgumentParser(description="NOAH — memory-first AI engineering")
        sub = parser.add_subparsers(dest="cmd")
        sub.add_parser("doctor", help="Verify release files and check local prerequisites")
        s = sub.add_parser("status", help="Read-only memory chain summary")
        s.add_argument("--store")
        p = sub.add_parser("plugin", help="Build a verified native Claude plugin")
        p.add_argument("--out")
        sub.add_parser("setup", help="Choose a workflow")
        sub.add_parser("run", help="Start an interactive assignment or pass runtime flags")
        sub.add_parser("bridge", help="Provider memory exchange; use bridge --help")
        sub.add_parser("install", help="Link this checkout into your user bin")
        parser.add_argument("--version", action="store_true")
        a = parser.parse_args(args)
        if a.version:
            print("NOAH native " + release_files()[0] + " / companion 1.4.5")
            return 0
        if a.cmd == "doctor": return doctor()
        if a.cmd == "status": return status(a.store)
        if a.cmd == "plugin": return package(a.out)
        if a.cmd == "setup": return setup()
        if a.cmd == "install": return install()
        parser.print_help()
        return 0
    except (ValueError, OSError, EOFError, KeyboardInterrupt) as exc:
        print("NOAH: " + (str(exc) or "cancelled"), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
