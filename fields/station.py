from typing import ClassVar

from scapy.fields import MACField, SignedByteField
from scapy.packet import Packet


class UplinkStation(Packet):
    name = "HLP Payload Station"

    fields_desc: ClassVar[list] = [
        MACField       ("bssid", "00:00:00:00:00:00"),
        SignedByteField("rssi",  None),
    ]

    def extract_padding(self, s):
        return b"", s