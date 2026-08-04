#!/usr/bin/env python3
"""Collect a compiled OpenModelica model and its runtime libraries.

An OpenModelica simulation executable links against a couple of dozen DLLs that
live inside the OpenModelica installation. A machine without OpenModelica has
none of them, so the executable is useless on its own -- the libraries have to
travel with it.

This script resolves that dependency set with ``ldd`` (shipped inside the
OpenModelica MSYS toolchain), keeps only the libraries that come from the
OpenModelica installation, and copies them next to the executable in the
repository's ``model/`` directory.

Typical use::

    python tools/collect_model_artifacts.py --build-dir BUILD --model PKG.MODEL

Re-running is safe: existing files are overwritten.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

# Default OpenModelica install root. Override with --om-home.
DEFAULT_OM_HOME = Path("C:/Program Files/OpenModelica1.27.0-64bit")

# ldd prints "name => /c/path/to/name (0xbase)"; capture name and path.
LDD_LINE = re.compile(r"^\s*(?P<name>\S+)\s*=>\s*(?P<path>.+?)\s*\(0x[0-9a-f]+\)\s*$")

# Files the simulation needs at runtime beyond the executable itself.
#   _init.xml  -- default parameter values; the exe refuses to start without it
#   _info.json -- model metadata
SUPPORT_SUFFIXES = ("_init.xml", "_info.json", "_external_functions.json")

# Jacobian sparsity patterns (_JacA.bin, _JacB.bin, ...). The solver opens
# these during initialisation and aborts if they are missing, so they are just
# as required as _init.xml despite looking like build scratch.
SUPPORT_GLOBS = ("_Jac*.bin",)


class CollectionError(RuntimeError):
    """Raised when the artefacts cannot be collected."""


@dataclass(frozen=True)
class Dependency:
    """A single resolved shared library."""

    name: str
    path: Path

    @property
    def size(self) -> int:
        """Size of the library on disk, in bytes."""
        return self.path.stat().st_size


class ArtifactCollector:
    """Resolves and copies everything a simulation executable needs to run."""

    def __init__(self, build_dir: Path, model: str, om_home: Path) -> None:
        """Store the locations this collector works with.

        Args:
            build_dir: Directory holding the compiled executable.
            model: Fully qualified model name, e.g. ``Package.Model``.
            om_home: Root of the OpenModelica installation.
        """
        self.build_dir = build_dir
        self.model = model
        self.om_home = om_home

    @property
    def executable(self) -> Path:
        """Path to the compiled simulation executable."""
        return self.build_dir / f"{self.model}.exe"

    @property
    def ldd(self) -> Path:
        """Path to the ``ldd`` shipped with OpenModelica."""
        return self.om_home / "tools" / "msys" / "usr" / "bin" / "ldd.exe"

    def _msys_to_windows(self, raw: str) -> Path:
        """Convert an MSYS-style path (``/c/Users/...``) to a Windows path."""
        match = re.match(r"^/(?P<drive>[a-zA-Z])/(?P<rest>.*)$", raw)
        if match:
            return Path(f"{match.group('drive').upper()}:/{match.group('rest')}")
        return Path(raw)

    def resolve_dependencies(self) -> list[Dependency]:
        """Return the OpenModelica libraries the executable links against.

        System libraries under ``C:/Windows`` are excluded -- every Windows
        machine already has those.
        """
        if not self.ldd.is_file():
            raise CollectionError(f"ldd not found at {self.ldd}")

        # ldd can only report a library's location if the loader can find it,
        # so OpenModelica's own bin/ has to be on PATH for the child process.
        env = os.environ.copy()
        env["PATH"] = os.pathsep.join(
            [
                str(self.om_home / "bin"),
                str(self.om_home / "tools" / "msys" / "ucrt64" / "bin"),
                env.get("PATH", ""),
            ]
        )

        result = subprocess.run(
            [str(self.ldd), self.executable.name],
            cwd=self.build_dir,
            capture_output=True,
            text=True,
            check=False,
            env=env,
        )
        if result.returncode != 0 and not result.stdout:
            raise CollectionError(f"ldd failed: {result.stderr.strip()}")

        om_root = str(self.om_home).replace("\\", "/").lower()
        dependencies: list[Dependency] = []
        for line in result.stdout.splitlines():
            match = LDD_LINE.match(line)
            if not match:
                continue
            path = self._msys_to_windows(match.group("path"))
            if str(path).replace("\\", "/").lower().startswith(om_root):
                dependencies.append(Dependency(match.group("name"), path))
        return sorted(dependencies, key=lambda d: d.name.lower())

    def support_files(self) -> list[Path]:
        """Return the non-library files the executable reads at startup."""
        found = []
        for suffix in SUPPORT_SUFFIXES:
            candidate = self.build_dir / f"{self.model}{suffix}"
            if candidate.is_file():
                found.append(candidate)
        for pattern in SUPPORT_GLOBS:
            found.extend(sorted(self.build_dir.glob(f"{self.model}{pattern}")))
        return found

    def collect(self, destination: Path) -> int:
        """Copy the executable, its support files and its libraries.

        Args:
            destination: Directory to populate.

        Returns:
            Total number of bytes copied.
        """
        if not self.executable.is_file():
            raise CollectionError(f"executable not found: {self.executable}")

        destination.mkdir(parents=True, exist_ok=True)
        total = 0

        for source in [self.executable, *self.support_files()]:
            shutil.copy2(source, destination / source.name)
            total += source.stat().st_size
            print(f"  {source.name:<52}{source.stat().st_size:>12,}")

        for dependency in self.resolve_dependencies():
            shutil.copy2(dependency.path, destination / dependency.name)
            total += dependency.size
            print(f"  {dependency.name:<52}{dependency.size:>12,}")

        return total


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--build-dir",
        type=Path,
        required=True,
        help="directory containing the compiled executable",
    )
    parser.add_argument(
        "--model",
        required=True,
        help="fully qualified model name, e.g. NonInteractingTanks.TwoConnectedTanks",
    )
    parser.add_argument(
        "--destination",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "model",
        help="where to place the collected artefacts (default: <repo>/model)",
    )
    parser.add_argument(
        "--om-home",
        type=Path,
        default=DEFAULT_OM_HOME,
        help=f"OpenModelica installation root (default: {DEFAULT_OM_HOME})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    args = parse_args(argv)
    collector = ArtifactCollector(args.build_dir, args.model, args.om_home)

    print(f"Collecting {args.model} into {args.destination}\n")
    try:
        total = collector.collect(args.destination)
    except CollectionError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    print(f"\n  {'TOTAL':<52}{total:>12,}  ({total / 1024 / 1024:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
