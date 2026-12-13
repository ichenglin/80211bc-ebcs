import requests

from constants.geo import GEO_URL
from constants.metadata import MetadataType
from fields.station import UplinkStation
from modules.metadata import metadata_get
from objects.coord import Coordinate
from packets.record import UplinkRecord


def geo_locate(records: list[UplinkRecord], api: str) -> Coordinate:
    if (len(records) <= 0):
        raise RuntimeError("No records provided")
    # geolocate using device provided stations
    stations = records[0].hlp_payload.stations
    if (len(stations) > 0):
        return geo_stations(records[0].hlp_payload.stations, api)
    # geolocate using ap as stations
    return geo_stations([
        UplinkStation(
            bssid=metadata_get(record.metadata_list, MetadataType.BSSID),
            rssi =int.from_bytes(metadata_get(record.metadata_list, MetadataType.RSSI), byteorder='big', signed=True)
        ) for record in records
    ], api)

def geo_stations(stations: list[UplinkStation], api: str) -> Coordinate:
    payload = {
        "considerIp":       False,
        "wifiAccessPoints": [{
            "macAddress":     station.bssid,
            "signalStrength": station.rssi
        } for station in stations]
    }
    result   = requests.post(f"{GEO_URL}{api}", json=payload)
    response = result.json()
    error    = response.get("error", None)
    if error:
        raise RuntimeError(f"Geolocation error: {error.get('message', 'Unknown')}")
    return Coordinate(response["location"]["lat"], response["location"]["lng"], response["accuracy"])