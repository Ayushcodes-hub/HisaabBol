from pathlib import Path
from getpass import getpass
from urllib.parse import quote

print("\nHisaabBol - Supabase Database Configuration")
print("Password input is hidden. Paste your NEW database password and press Enter.\n")

password = getpass("Database password: ")

if not password:
    print("ERROR: No password entered.")
    raise SystemExit(1)

username = "postgres.uryxcvkdghzvskairpix"
host = "aws-1-ap-southeast-2.pooler.supabase.com"

url = (
    f"postgresql+psycopg://{username}:"
    f"{quote(password, safe='')}@{host}:5432/postgres"
)

env_file = Path(".env")
lines = env_file.read_text(encoding="utf-8-sig").splitlines()
lines = [line for line in lines if not line.strip().startswith("DATABASE_URL=")]
lines.append("DATABASE_URL=" + url)
env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

print("\nSUCCESS: Database URL saved to backend/.env")
print("Your password has not been displayed.")
