"""System settings view: DB backup, restore, environment info."""
import os
import subprocess
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.http import FileResponse
from django.shortcuts import redirect, render

from common.permissions import ADMIN_ONLY, role_required


@role_required(*ADMIN_ONLY)
def index(request):
    backups_dir = Path(settings.BASE_DIR) / "backups"
    backups_dir.mkdir(exist_ok=True)
    backups = sorted(backups_dir.glob("*.sql"), key=os.path.getmtime, reverse=True)
    return render(request, "settings/index.html", {
        "backups": [{"name": b.name,
                     "size_kb": round(b.stat().st_size / 1024, 1),
                     "modified": datetime.fromtimestamp(b.stat().st_mtime)}
                    for b in backups[:25]],
        "db": settings.DATABASES["default"],
    })


@role_required(*ADMIN_ONLY)
def backup_now(request):
    backups_dir = Path(settings.BASE_DIR) / "backups"
    backups_dir.mkdir(exist_ok=True)
    db = settings.DATABASES["default"]
    filename = backups_dir / f"eaims_{datetime.now():%Y%m%d_%H%M%S}.sql"
    try:
        env = os.environ.copy()
        env["PGPASSWORD"] = db.get("PASSWORD", "")
        subprocess.run(
            [
                "pg_dump", "-h", db.get("HOST", "127.0.0.1"),
                "-p", str(db.get("PORT", 5432)),
                "-U", db.get("USER", "postgres"),
                "-d", db.get("NAME", ""), "-f", str(filename),
            ],
            check=True, env=env,
        )
        messages.success(request, f"Backup saved: {filename.name}")
    except FileNotFoundError:
        messages.error(request,
                       "pg_dump not found - install PostgreSQL client tools.")
    except subprocess.CalledProcessError as exc:
        messages.error(request, f"Backup failed: {exc}")
    return redirect("settingsapp:index")


@role_required(*ADMIN_ONLY)
def backup_download(request, name: str):
    path = Path(settings.BASE_DIR) / "backups" / name
    if not path.is_file():
        messages.error(request, "Backup file not found.")
        return redirect("settingsapp:index")
    return FileResponse(path.open("rb"), as_attachment=True, filename=name)
