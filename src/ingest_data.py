
import requests
import zipfile
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

BRONZE_DIR = BASE_DIR / "data" / "bronze"

BRONZE_DIR.mkdir(parents=True, exist_ok=True)


# Online Retail II source
RETAIL_URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"

ZIP_FILE = BRONZE_DIR / "online_retail_ii.zip"

EXTRACT_DIR = BRONZE_DIR / "online+retail+ii"


# Download Online Retail II
if not EXTRACT_DIR.exists():

    print("Downloading Online Retail II...")

    response = requests.get(RETAIL_URL)
    response.raise_for_status()

    with open(ZIP_FILE, "wb") as file:
        file.write(response.content)

    print("Download completed!")

    # Extract ZIP file
    with zipfile.ZipFile(ZIP_FILE, "r") as zip_ref:
        zip_ref.extractall(EXTRACT_DIR)

    print("Excel file extracted!")

else:
    print("Online Retail II already exists. Skipping download.")


# Exchange Rates source
FX_URL = "https://api.frankfurter.dev/v1/2009-12-01..2011-12-09?base=GBP&symbols=EUR,USD"

FX_FILE = BRONZE_DIR / "exchange_rates.json"


# Download Exchange Rates
if not FX_FILE.exists():

    print("Downloading Exchange Rates...")

    response = requests.get(FX_URL)
    response.raise_for_status()

    with open(FX_FILE, "w", encoding="utf-8") as file:
        file.write(response.text)

    print("Exchange Rates saved!")

else:
    print("Exchange Rates already exist. Skipping download.")


print("\nIngestion completed successfully!")
