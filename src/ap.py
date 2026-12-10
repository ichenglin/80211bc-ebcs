import os
import socket
from collections.abc import Callable
from urllib.parse import urlparse

from dotenv import load_dotenv
from scapy.all import IP, TCP, Dot11, Packet, RadioTap, send, sniff

from constants.metadata import MetadataType
from fields.metadata import UplinkMetadata
from modules.mac import mac_bc
from modules.report import (
    report_ap_listen,
    report_record,
    report_uplink,
)
from modules.timer import Timer
from packets.record import UplinkRecord
from packets.uplink import BcUplink

load_dotenv()

ap_interface      = os.getenv("AP_INTERFACE")
ap_location       = os.getenv("AP_LOCATION")
ap_streams        = os.getenv("AP_STREAM").split(",")
forward_interface = os.getenv("FORWARD_INTERFACE")
forward_enabled   = (os.getenv("FORWARD_ENABLED", "false").lower() == "true")

def ap_main() -> None:
    report_ap_listen()
    sniff(iface=ap_interface, prn=ap_sniff, store=0)

def ap_sniff(packet: Packet) -> None:
    with Timer("Packet Processing"):
        if (not ap_bc(packet)):
            return
        report_uplink(packet)
        ap_forward(packet)
    Timer.report()

def ap_forward(packet: BcUplink) -> None:
    rssi_present = (packet.haslayer(RadioTap) and hasattr(packet[RadioTap], "dBm_AntSignal"))
    rssi_value   = (packet[RadioTap].dBm_AntSignal if rssi_present else 0)
    if (not forward_enabled):
        return
    uri = ap_uri(packet)
    if not uri:
        return
    metadata = []
    ap_metadata(metadata, MetadataType.TX_TIME,   lambda: packet.frame_tx_time.to_bytes(4, byteorder="big"), packet.frame_tx_time_present)
    ap_metadata(metadata, MetadataType.COUNT,     lambda: packet.frame_count  .to_bytes(6, byteorder="big"), packet.frame_count_present)
    ap_metadata(metadata, MetadataType.SIGNATURE, lambda: packet.frame_signature,                            True)
    ap_metadata(metadata, MetadataType.RSSI,      lambda: rssi_value          .to_bytes(1, signed=True),     rssi_present)
    ap_metadata(metadata, MetadataType.LOCATION,  lambda: ap_location,                                       True)
    packet = (
        IP (dst  =uri[0]) /
        TCP(dport=uri[1], flags="PA") /
        UplinkRecord(
            metadata_list=metadata,
            hlp_payload  =packet.hlp_payload
        )
    )
    report_record(packet, "Forwarded")
    send(packet, iface=forward_interface, verbose=False)

def ap_bc(packet: Packet) -> bool:
    if (not packet.haslayer(Dot11)):
        return False
    addr3 = packet[Dot11].addr3
    if (not addr3):
        return False
    if (not mac_bc(addr3)):
        return False
    if (not packet.haslayer(BcUplink)):
        return False
    return (addr3[9:] in ap_streams)

def ap_uri(packet: BcUplink) -> tuple[str, int] | None:
    url  = urlparse(f"//{packet.uri.decode('utf-8', errors='ignore')}")
    host = url.hostname
    port = url.port
    if ((not host) or (not port)):
        return None
    ip = socket.gethostbyname(host)
    return ip, port

def ap_metadata(metadata: list[UplinkMetadata], type: MetadataType, value: Callable[[], bytes], present: bool) -> None:
    if (not present):
        return
    metadata.append(UplinkMetadata(meta_type=type, meta_value=value()))

if __name__ == "__main__":
    ap_main()
