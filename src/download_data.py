import os
import requests
import sys
import tempfile
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.cohort import read_component, DEMO_COLUMNS, BODY_COLUMNS, BP_COLUMNS

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Official CDC NHANES 2021-2023 URLs
URLS = {
    "DEMO_L.XPT": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/DEMO_L.XPT",
    "BMX_L.XPT": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BMX_L.XPT",
    "BPXO_L.XPT": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BPXO_L.XPT",
}
REQUIRED_COLUMNS = dict(zip(URLS, [DEMO_COLUMNS, BODY_COLUMNS, BP_COLUMNS]))


def download_nhanes_files():
  for filename, url in URLS.items():
    dest = os.path.join(DATA_DIR, filename)
    if os.path.exists(dest):
      read_component(Path(dest), REQUIRED_COLUMNS[filename])
      size_mb = os.path.getsize(dest) / (1024 * 1024)
      print(f"[EXISTS] {filename} ({size_mb:.2f} MB)")
      continue

    print(f"[DOWNLOADING] {filename} ...")
    partial = None
    try:
      with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        with tempfile.NamedTemporaryFile(dir=DATA_DIR, suffix=".part", delete=False) as f:
          partial = Path(f.name)
          for chunk in response.iter_content(chunk_size=65536):
            if chunk:
              f.write(chunk)
      read_component(partial, REQUIRED_COLUMNS[filename])
      os.replace(partial, dest)
      size_mb = os.path.getsize(dest) / (1024 * 1024)
      print(f"[SAVED] {filename} ({size_mb:.2f} MB)")
    except Exception as e:
      print(f"[ERROR] Failed to download {filename}: {e}")
      raise
    finally:
      if partial is not None:
        partial.unlink(missing_ok=True)


if __name__ == "__main__":
  download_nhanes_files()
