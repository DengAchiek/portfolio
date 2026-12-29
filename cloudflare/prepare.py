"""Prepare local Django modules and proxy commands to Wrangler."""

import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SOURCE_PACKAGES = ("portfolio_project", "siteapp")


def run(*command):
  subprocess.run(command, cwd=ROOT, check=True)


def prepare_worker():
  run(sys.executable, "manage.py", "collectstatic", "--noinput")
  run(sys.executable, "-m", "pywrangler", "sync")

  vendor_root = ROOT / "python_modules"
  for package in SOURCE_PACKAGES:
    source = ROOT / package
    destination = vendor_root / package
    if destination.exists():
      shutil.rmtree(destination)
    shutil.copytree(
      source,
      destination,
      ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )


def main():
  if len(sys.argv) < 2:
    raise SystemExit("Usage: prepare.py <wrangler command> [options]")

  prepare_worker()
  run("npx", "wrangler", *sys.argv[1:])


if __name__ == "__main__":
  main()
