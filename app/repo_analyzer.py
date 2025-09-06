import re
from pathlib import Path
from typing import Dict
from git import Repo

def _detect_python(fr_text: str) -> str:
    libs = fr_text.lower()
    if "flask" in libs:
        return "flask"
    if "django" in libs:
        return "django"
    if "fastapi" in libs:
        return "fastapi"
    return "python"

def _read_text(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""

def analyze_repo(repo_url: str, build_dir: Path) -> Dict:
    checkout_dir = build_dir / "repo"
    Repo.clone_from(repo_url, checkout_dir)

    info = {
        "path": str(checkout_dir),
        "has_requirements": (checkout_dir / "requirements.txt").exists(),
        "has_package_json": (checkout_dir / "package.json").exists(),
        "has_dockerfile": (checkout_dir / "Dockerfile").exists() or (checkout_dir / "dockerfile").exists(),
        "framework": None,
        "start_command": None,
        "port": None,
    }

    # Python detection
    if info["has_requirements"]:
        reqs = _read_text(checkout_dir / "requirements.txt")
        info["framework"] = _detect_python(reqs)
        if "gunicorn" in reqs.lower():
            info["start_command"] = "gunicorn -b 0.0.0.0:${PORT:-80} wsgi:app"
        elif info["framework"] == "flask":
            info["start_command"] = "python3 app.py"
        elif info["framework"] == "fastapi":
            info["start_command"] = "uvicorn main:app --host 0.0.0.0 --port ${PORT:-80}"
        elif info["framework"] == "django":
            info["start_command"] = "python3 manage.py runserver 0.0.0.0:${PORT:-80}"
        else:
            info["start_command"] = "python3 app.py"

    # Node detection
    if info["has_package_json"]:
        pj = _read_text(checkout_dir / "package.json")
        info["framework"] = info["framework"] or "node"
        # Try to find "start" script
        m = re.search(r'"start"\s*:\s*"([^"]+)"', pj)
        if m:
            info["start_command"] = "npm run start"
        else:
            info["start_command"] = "node server.js"

        # Guess port 3000 if mentioned
        if re.search(r'PORT["\']?\s*[:=]\s*["\']?3000', pj) or "3000" in pj:
            info["port"] = 3000

    # Docker presence
    if info["has_dockerfile"]:
        info["framework"] = info["framework"] or "docker"

    if info["port"] is None:
        info["port"] = 80

    return info