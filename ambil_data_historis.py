"""
Ambil data cuaca historis per jam dari Open-Meteo (Archive API) untuk Jebres, Surakarta.
Hasil: data/historis_openmeteo.csv

Kolom disamakan dengan data BMKG (t, hu, tcc, tp, ws, wd_deg) supaya mudah dibandingkan.
Semua waktu dalam UTC, sama seperti kolom utc_datetime di jebres_forecast.csv.

Pemakaian:
    pip install requests pandas
    python ambil_data_historis.py
"""
import os
import time

import pandas as pd
import requests

# Koordinat perkiraan pusat Kelurahan Jebres. Cek ulang lewat Google Maps bila perlu.
LAT = -7.5568
LON = 110.8545

from datetime import date, timedelta
START_DATE = "2022-01-01"
END_DATE = (date.today() - timedelta(days=7)).isoformat() 

URL = "https://archive-api.open-meteo.com/v1/archive"
HOURLY = [
    "temperature_2m",
    "relative_humidity_2m",
    "cloud_cover",
    "precipitation",
    "wind_speed_10m",
    "wind_direction_10m",
    "weather_code",
]
RENAME = {
    "time": "utc_datetime",
    "temperature_2m": "t",
    "relative_humidity_2m": "hu",
    "cloud_cover": "tcc",
    "precipitation": "tp",
    "wind_speed_10m": "ws",
    "wind_direction_10m": "wd_deg",
    "weather_code": "wmo_code",
}


def ambil_per_tahun(tahun_awal, tahun_akhir):
    frames = []
    for tahun in range(tahun_awal, tahun_akhir + 1):
        mulai = max(pd.Timestamp(f"{tahun}-01-01"), pd.Timestamp(START_DATE))
        akhir = min(pd.Timestamp(f"{tahun}-12-31"), pd.Timestamp(END_DATE))
        params = {
            "latitude": LAT,
            "longitude": LON,
            "start_date": mulai.strftime("%Y-%m-%d"),
            "end_date": akhir.strftime("%Y-%m-%d"),
            "hourly": ",".join(HOURLY),
            "timezone": "GMT",          # UTC
            "wind_speed_unit": "kmh",   # sama dengan BMKG (km/jam)
        }
         for percobaan in range(3):
            try:
                r = requests.get(URL, params=params, timeout=60)
                r.raise_for_status()
                break
            except requests.RequestException as e:
                print(f"Percobaan {percobaan + 1} gagal: {e}")
                if percobaan == 2:
                    raise
                time.sleep(5 * (percobaan + 1))
        df = pd.DataFrame(r.json()["hourly"])
        frames.append(df)
        print(f"{tahun}: {len(df)} baris")
        time.sleep(1)  # sopan terhadap API gratis
    return pd.concat(frames, ignore_index=True)


def main():
    df = ambil_per_tahun(
        pd.Timestamp(START_DATE).year, pd.Timestamp(END_DATE).year
    )
    df = df.rename(columns=RENAME)
    df["utc_datetime"] = pd.to_datetime(df["utc_datetime"])
    df["local_datetime"] = df["utc_datetime"] + pd.Timedelta(hours=7)  # WIB
    df = df.drop_duplicates(subset="utc_datetime").sort_values("utc_datetime")
    
    if len(df) < 40000:
        raise SystemExit(f"Data terlalu sedikit ({len(df)} baris), file lama tidak ditimpa.")

    os.makedirs("data", exist_ok=True)
    df.to_csv("data/historis_openmeteo.csv", index=False)

    print("\nSelesai. Ringkasan:")
    print(df.describe().T[["count", "min", "mean", "max"]])
    print("\nNilai hilang per kolom:")
    print(df.isna().sum())


if __name__ == "__main__":
    main()
