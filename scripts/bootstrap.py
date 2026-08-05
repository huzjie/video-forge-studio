"""Bootstrap script: create venv, install deps, init db, run smoke test."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd: list[str], cwd: Path = ROOT) -> None:
    print(f"> {' '.join(cmd)}")
    subprocess.run(cmd, cwd=str(cwd), check=True)


def main() -> None:
    venv = ROOT / ".venv"
    python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

    if not python.exists():
        print("[1/4] Creating virtualenv...")
        run([sys.executable, "-m", "venv", str(venv)])

    print("[2/4] Installing dependencies...")
    run([str(python), "-m", "pip", "install", "--upgrade", "pip"])
    run([str(python), "-m", "pip", "install", "-r", str(ROOT / "requirements-dev.txt")])

    print("[3/4] Initializing database...")
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    subprocess.run(
        [str(python), "-m", "videoforge.cli.commands.init", "db"],
        cwd=str(ROOT), env=env, check=False,
    )

    print("[4/4] Ensuring admin + seeding demo...")
    subprocess.run(
        [str(python), "-m", "videoforge.cli.commands.init", "ensure-admin"],
        cwd=str(ROOT), env=env, check=False,
    )
    subprocess.run(
        [str(python), "-m", "videoforge.cli.commands.init", "seed-demo"],
        cwd=str(ROOT), env=env, check=False,
    )

    print("\n✅ Bootstrap complete. Run:")
    print("   uvicorn videoforge.main:app --reload   (API)")
    print("   cd web && npm install && npm run dev   (Web)")


if __name__ == "__main__":
    main()
