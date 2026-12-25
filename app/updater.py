import hashlib, json, os, sqlite3, subprocess, sys, tempfile, urllib.request
from pathlib import Path

APP_VERSION = "1.0.1"
VERSION_URL = "https://github.com/MZelayaa3/tecnimotor-updates/releases/latest/download/version.json"

def data_dir() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "TECNI-MOTOR"
    (base / "backups").mkdir(parents=True, exist_ok=True)
    return base

def init_db() -> Path:
    db_path = data_dir() / "tecnimotor.db"
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            vehicle TEXT,
            plate TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS daily_closings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            close_date TEXT NOT NULL,
            cash REAL DEFAULT 0,
            transfer REAL DEFAULT 0,
            expenses REAL DEFAULT 0,
            sales_total REAL DEFAULT 0,
            labor_total REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folio TEXT UNIQUE,
            client_name TEXT,
            plate TEXT,
            parts_total REAL DEFAULT 0,
            cost_total REAL DEFAULT 0,
            labor_total REAL DEFAULT 0,
            total REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    conn.close()
    return db_path

def parse_ver(v: str):
    return tuple(int(x) for x in v.strip().split(".") if x.isdigit())

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower()

def check_and_update(url: str = VERSION_URL):
    try:
        with urllib.request.urlopen(url, timeout=8) as r:
            meta = json.loads(r.read().decode("utf-8-sig"))
    except Exception as e:
        return {"updated": False, "reason": f"sin_conexion: {e}"}

    remote_ver = str(meta.get("version", "0.0.0"))
    if parse_ver(remote_ver) <= parse_ver(APP_VERSION):
        return {"updated": False, "reason": "al_dia", "version": APP_VERSION}

    dl_url = meta.get("url")
    expected_hash = str(meta.get("sha256", "")).lower().strip()
    if not dl_url or not expected_hash:
        return {"updated": False, "reason": "metadata_incompleta"}

    tmp_exe = Path(tempfile.gettempdir()) / "TECNI-MOTOR-Setup-update.exe"
    urllib.request.urlretrieve(dl_url, tmp_exe)
    actual_hash = sha256_file(tmp_exe)
    if actual_hash != expected_hash:
        tmp_exe.unlink(missing_ok=True)
        return {"updated": False, "reason": "hash_mismatch"}

    subprocess.Popen([str(tmp_exe), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"], close_fds=True)
    return {"updated": True, "version": remote_ver, "installer": str(tmp_exe)}

if __name__ == "__main__":
    db = init_db()
    print(f"DB lista en: {db} | Version actual: {APP_VERSION}")
    if "--check-update" in sys.argv:
        print(json.dumps(check_and_update(), ensure_ascii=False))


