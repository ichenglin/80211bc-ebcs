from typing import ClassVar

from scapy.fields import FieldLenField, PacketLenField, PacketListField
from scapy.layers.inet import TCP
from scapy.packet import Packet, bind_layers

from constants.field import FieldFormat
from fields.metadata import UplinkMetadata
from packets.payload import BcPayload


class UplinkRecord(Packet):
    name = "Uplink Record"
    fields_desc: ClassVar[list] = [
        FieldLenField  ("metadata_count", None, count_of="metadata_list", fmt=FieldFormat.UINT8),
        PacketListField("metadata_list",  [],   UplinkMetadata, count_from=lambda packet: packet.metadata_count),
        FieldLenField  ("payload_len",    None, length_of="hlp_payload", fmt=FieldFormat.UINT16),
        PacketLenField ("hlp_payload",    None, BcPayload, length_from=lambda packet: packet.payload_len),
    ]

bind_layers(TCP, UplinkRecord)