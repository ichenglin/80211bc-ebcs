from typing import ClassVar

from scapy.all import FieldLenField, Packet, PacketListField
from scapy.fields import MACField

from constants.field import FieldFormat
from fields.station import UplinkStation


class BcPayload(Packet):
    name = "Uplink HLP Payload"

    fields_desc: ClassVar[list] = [
        MACField        ("identifier",  "00:00:00:00:00:00"),
        FieldLenField   ("station_len", None, count_of="stations", fmt=FieldFormat.UINT16),
        PacketListField ("stations",    [], UplinkStation, count_from=lambda packet: packet.station_len)
    ]