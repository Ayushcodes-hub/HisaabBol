from pathlib import Path
from getpass import getpass
from urllib.parse import quote

env_file = Path(__file__).parent / ".env"

if not env_file.exists():
    raise SystemExit("ERROR: backend/.env not found.")

password = getpass("Paste NEW Supabase database password (input hidden): ")
if not password:
    raise SystemExit("ERROR: Empty password.")

username = "postgres.uryxcvkdghzvskairpix"
host = "aws-1-ap-southeast-2.pooler.supabase.com"
url = f"postgresql+psycopg://{username}:{quote(password, safe='')}@{host}:5432/postgres"

lines = env_file.read_text(encoding="utf-8-sig").splitlines()
lines = [line for line in lines if not line.strip().startswith("DATABASE_URL=")]
lines.append("DATABASE_URL=" + url)
env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

print("SUCCESS: backend/.env updated. Password hidden.")
