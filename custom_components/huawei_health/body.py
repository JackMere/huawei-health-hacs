"""Body composition from the smart scale (getHealthData type 8).

The upstream integration only reads the getHealthStat families: heart rate,
sleep, stress and exercise intensity.  A Huawei smart scale uploads a separate
record family, ``WEIGHT_BODYFAT_BROAD``, which carries the weight plus the body
metrics the Health app shows.  This module turns those records into one row per
day so the coordinator can merge them into its day table.
"""

from __future__ import annotations

import json
import logging
from datetime import date, timedelta
from typing import Any

from .client import (
    HuaweiAuthError,
    HuaweiError,
    HuaweiHealthClient,
    day_int,
    day_windows,
    to_float,
)

_LOGGER = logging.getLogger(__name__)

BODY_TYPE_ID = 8
SAMPLE_KEY = "WEIGHT_BODYFAT_BROAD"

# cloud field -> metric name in the coordinator's day table
BODY_FIELDS = {
    "bodyWeight": "weight_kg",
    "bodyFatRate": "body_fat_pct",
    "bodyFat": "body_fat_kg",
    "bmi": "bmi",
    "visceralFatLevel": "visceral_fat",
    "muscleMass": "muscle_mass_kg",
    "skeletalMusclelMass": "skeletal_muscle_kg",
    "boneSalt": "bone_salt_kg",
    "basalMetabolism": "bmr_kcal",
    "bodyScore": "body_score",
    "bodyAge": "body_age",
    "proteinRate": "protein_pct",
    "moistureRate": "water_pct",
    "moisture": "water_kg",
    "impedance": "impedance",
    "height": "height_cm",
    "heartRate": "scale_heart_rate",
}


def _measurement(point: dict) -> dict[str, Any] | None:
    """A sample point -> the metrics it carries, or None when it is empty."""
    raw = point.get("value")
    if not isinstance(raw, str):
        return None
    try:
        payload = json.loads(raw)
    except ValueError:
        return None
    if not isinstance(payload, dict):
        return None
    # A "weight only" weighing (conflictFlag 2) has no impedance, so the body
    # metrics are simply absent; the weight is still worth keeping.
    if not payload.get("bodyWeight") and not payload.get("bodyFatRate"):
        return None
    row: dict[str, Any] = {}
    for key, name in BODY_FIELDS.items():
        value = to_float(payload.get(key))
        if value is not None and value > 0:
            row[name] = value
    return row or None


def body_series(client: HuaweiHealthClient, days: int = 3) -> list[dict[str, Any]]:
    """One row per day holding the last scale measurement of that day."""
    end = day_int(date.today())
    start = day_int(date.today() - timedelta(days=max(days, 1) - 1))
    rows: dict[str, dict[str, Any]] = {}
    for window_start, window_end in day_windows(start, end):
        try:
            response = client.health_data(window_start, window_end, BODY_TYPE_ID)
        except HuaweiAuthError:
            raise
        except HuaweiError as err:
            # The endpoint refuses spans wider than ten days, and an account with
            # no scale answers cleanly with an empty table; neither is fatal.
            _LOGGER.debug("Huawei Health scale read failed (%s..%s): %s",
                          window_start, window_end, err)
            continue
        for day_key, records in (response.get("data") or {}).items():
            digits = str(day_key)
            if len(digits) != 8 or not digits.isdigit():
                continue
            iso = "%s-%s-%s" % (digits[:4], digits[4:6], digits[6:])
            best_stamp, best = -1.0, None
            for record in records or []:
                if not isinstance(record, dict):
                    continue
                for point in record.get("samplePoints") or []:
                    if not isinstance(point, dict) or point.get("key") != SAMPLE_KEY:
                        continue
                    row = _measurement(point)
                    if row is None:
                        continue
                    stamp = to_float(point.get("startTime")) or 0.0
                    if stamp >= best_stamp:
                        best_stamp, best = stamp, row
            if best:
                rows[iso] = {"date": iso, **best}
    return [rows[key] for key in sorted(rows)]
