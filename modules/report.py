from collections import defaultdict

from scapy.layers.dot11 import Dot11
from scapy.layers.inet import IP, TCP

from constants.base import ActionValue
from constants.metadata import MetadataType
from objects.coord import Coordinate
from objects.tstat import TimerStat
from packets.base import BcBase
from packets.payload import BcPayload
from packets.record import UplinkRecord
from packets.uplink import BcUplink


def report_ap_listen() -> None:
    print("[*] Listening for EBCS Uplink Frames...")

def report_destination_listen(interface: str) -> None:
    print("[*] Listening for Uplink Records...")
    if (interface == "lo"):
        print(f"{' ' * 4}NOTE: Listening on loopback interface may result in duplicate packet captures")

def report_uplink(packet: BcUplink) -> None:
    dot11  = packet[Dot11]
    base   = packet[BcBase]
    uplink = packet[BcUplink]
    print("\n[+] Captured Uplink Packet")
    report_line("MAC",                  dot11.addr2,                                 True)
    report_line("Action",               f"{ActionValue(base.action).name}",          True)
    report_line("URI",                  uplink.uri.decode("utf-8", errors="ignore"), True)
    report_payload(uplink.hlp_payload)
    report_line("STA Certificate",      uplink.sta_certificate,      uplink.sta_certificate_present)
    report_line("Frame Tx Time",        uplink.frame_tx_time,        uplink.frame_tx_time_present)
    report_line("Frame Count",          uplink.frame_count,          uplink.frame_count_present)
    report_line("Frame Signature Type", uplink.frame_signature_type, uplink.frame_signature_type)
    report_line("Frame Signature",      uplink.frame_signature,      uplink.frame_signature_type)

def report_record(packet: UplinkRecord, action: str) -> None:
    ip     = packet[IP]
    tcp    = packet[TCP]
    record = packet[UplinkRecord]
    print(f"\n[+] {action} Uplink Record")
    report_line("IP",       ip.dst,    True)
    report_line("Port",     tcp.dport, True)
    report_payload(record.hlp_payload, stations=True)
    report_line("Metadata", None,      True)
    for metadata in record.metadata_list:
        report_line(
            MetadataType(metadata.meta_type).name,
            metadata.meta_value,
            True,
            depth=2
        )

def report_geolocate(coordinate: Coordinate, error: (str | None)) -> None:
    print("\n[+] Geolocate Result")
    if (error is not None):
        report_line("Error",     error,                      True)
    else:
        report_line("Latitude",  coordinate.latitude,        True)
        report_line("Longitude", coordinate.longitude,       True)
        report_line("Accuracy",  f"{coordinate.accuracy} m", True)

def report_timer(stats: defaultdict[str, TimerStat]) -> None:
    print("\n[!] Timer Report")
    for name, stat in stats.items():
        total     = (stat.total / 1_000_000)
        frequency = (stat.count / (stat.age() / 1_000_000_000))
        average   = (total      / stat.count)
        report_line(name,        None,                  True, depth=1)
        report_line("Runs",      stat.count,            True, depth=2)
        report_line("Total",     f"{total:.3f} ms",     True, depth=2)
        report_line("Frequency", f"{frequency:.3f} Hz", True, depth=2)
        report_line("Average",   f"{average:.3f} ms",   True, depth=2)

def report_payload(hlp: BcPayload, stations: bool = False) -> None:
    # payload summary
    report_line("Payload",       None,            True)
    report_line("Identifier",    hlp.identifier,  True, depth=2)
    report_line("Station Count", hlp.station_len, True, depth=2)
    # station details
    if (not stations):
        return
    report_line("Stations", None, True)
    for station in hlp.stations:
        report_line(station.bssid, f"{station.rssi} dBm", True, depth=2)

def report_line(name: str, value: (str | None), condition: bool, depth: int = 1) -> None:
    if (not condition):
        return
    offset = 4 * depth
    print(f"{' ' * offset}- {name:<{25 - offset}}{f": {value}" if (value is not None) else ""}")