"""Official TLC inputs and schema checks."""
from hashlib import file_digest
from pathlib import Path
from urllib.request import urlopen
from shutil import copyfileobj
from tempfile import NamedTemporaryFile

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

START = pd.Timestamp("2024-04-01")
END = pd.Timestamp("2024-05-01")
ROOT = Path(__file__).resolve().parents[1]
BASE = "https://d37ci6vzurychx.cloudfront.net"
SOURCES = {
    "yellow_tripdata_2024-04.parquet": BASE + "/trip-data/yellow_tripdata_2024-04.parquet",
    "taxi_zone_lookup.csv": BASE + "/misc/taxi_zone_lookup.csv",
}
PICKUP, DROPOFF = "tpep_pickup_datetime", "tpep_dropoff_datetime"
NUMBERS = ("trip_distance", "fare_amount", "passenger_count",
           "PULocationID", "DOLocationID", "RatecodeID", "payment_type")


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        target = folder / name
        if target.exists():
            continue
        temporary = None
        try:
            with NamedTemporaryFile(dir=folder, delete=False) as handle:
                temporary = Path(handle.name)
                with urlopen(url, timeout=90) as response:
                    copyfileobj(response, handle)
            temporary.replace(target)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


def load(folder):
    trip_path, zone_path = (folder / name for name in SOURCES)
    parquet = pq.ParquetFile(trip_path)
    schema = parquet.schema_arrow
    for name in (PICKUP, DROPOFF, *NUMBERS):
        kind = schema.field(name).type
        valid = (pa.types.is_timestamp(kind) and kind.tz is None if name in (PICKUP, DROPOFF)
                 else pa.types.is_integer(kind) or pa.types.is_floating(kind))
        if not valid:
            raise TypeError(f"Unexpected TLC type for {name}: {kind}")
    trips = parquet.read().to_pandas(split_blocks=True, self_destruct=True)
    zones = pd.read_csv(zone_path, dtype={"LocationID": "Int16", "Borough": "string",
                                         "Zone": "string", "service_zone": "string"},
                        keep_default_na=False)
    if zones.LocationID.isna().any() or zones.LocationID.duplicated().any():
        raise ValueError("Taxi zone lookup requires unique, nonmissing location IDs")
    manifest = {}
    for path in (trip_path, zone_path):
        with path.open("rb") as handle:
            manifest[path.name] = {"url": SOURCES[path.name], "bytes": path.stat().st_size,
                                   "sha256": file_digest(handle, "sha256").hexdigest()}
    return trips, zones, schema, manifest
