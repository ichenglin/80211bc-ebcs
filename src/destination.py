import os

from dotenv import load_dotenv
from scapy.layers.inet import IP, TCP
from scapy.packet import Packet
from scapy.sendrecv import sniff

from modules.geo import geo_locate
from modules.report import report_destination_listen, report_geolocate, report_record
from packets.record import UplinkRecord

load_dotenv()

interface = os.getenv("DESTINATION_INTERFACE")
ip        = os.getenv("DESTINATION_IP")
port      = int(os.getenv("DESTINATION_PORT"))
api       = os.getenv("DESTINATION_API")

def destination_main() -> None:
    report_destination_listen(interface)
    sniff(
        iface  =interface,
        prn    =destination_sniff,
        store  =0,
        lfilter=(lambda packet: (
            packet.haslayer(IP)  and packet[IP].dst    == ip and
            packet.haslayer(TCP) and packet[TCP].dport == port
        ))
    )

def destination_sniff(packet: Packet) -> None:
    if packet.haslayer(UplinkRecord):
        report_record(packet, "Captured")
        try:
            report_geolocate(geo_locate([packet], api), None)
        except RuntimeError as error:
            report_geolocate(None, str(error))

if __name__ == "__main__":
    destination_main()
