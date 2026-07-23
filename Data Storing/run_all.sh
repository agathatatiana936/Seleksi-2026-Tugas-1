set -euo pipefail

if [[ ! -f ".env" ]]; then
  echo "File .env belum tersedia. Salin .env.example menjadi .env." >&2
  exit 1
fi

if [[ ! -d ".venv" ]]; then
  python3 -m venv .venv
fi

source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

python -m src.database.main all --reset

echo
echo "Database selesai dibuat, diisi, dan diverifikasi."
echo "Laporan: reports/database_report.json"
