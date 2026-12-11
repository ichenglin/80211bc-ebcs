from typing import ClassVar

from scapy.fields import (
    BitEnumField,
    BitField,
    ConditionalField,
    Field,
    FieldLenField,
    IntField,
    PacketLenField,
    StrLenField,
)
from scapy.packet import Packet, bind_layers

from constants.base import ActionValue
from constants.field import FieldFormat
from constants.uplink import FRAME_SIGNATURE_LENGTHS, FieldPresent, FrameSignatureType
from packets.base import BcBase
from packets.payload import BcPayload

FRAME_SIGNATURE_TYPES = {
    signature_type.value: signature_type.name
    for signature_type in FrameSignatureType
}

class FrameCountField(Field):
    """A six-octet, big-endian unsigned frame count."""

    def __init__(self, name: str, default: int = 0) -> None:
        super().__init__(name, default, "!6s")

    def i2m(self, pkt: Packet, value: int | None) -> bytes:
        return int(value or 0).to_bytes(6, "big")

    def m2i(self, pkt: Packet, value: bytes) -> int:
        return int.from_bytes(value, "big")


class BcUplink(BcBase):
    """
    Attributes:
        sta_certificate_present: Indicates if the STA certificate         is present
        frame_tx_time_present:   Indicates if the frame transmission time is present
        frame_count_present:     Indicates if the frame count             is present
        frame_signature_type:    The type of frame signature

        uri:                     The destination URI
        hlp_payload:             The HLP payload
        sta_certificate:         The optional STA certificate container
        frame_tx_time:           The optional frame transmission time
        frame_count:             The optional frame count
        frame_signature:         The optional frame signature
    """

    name = "EBCS Uplink"
    fields_desc: ClassVar[list] = [
        BitField    ("sta_certificate_present", FieldPresent.ABSENT,     1),
        BitField    ("frame_tx_time_present",   FieldPresent.ABSENT,     1),
        BitField    ("frame_count_present",     FieldPresent.ABSENT,     1),
        BitEnumField("frame_signature_type",    FrameSignatureType.HLSA, 3, FRAME_SIGNATURE_TYPES),
        BitField    ("reserved",                0x0,                     2),
        
        FieldLenField("uri_len", None, length_of="uri", fmt=FieldFormat.UINT8),
        StrLenField  ("uri",     b"",  length_from=lambda packet: packet.uri_len),
        
        FieldLenField ("payload_len", None, length_of="hlp_payload", fmt=FieldFormat.UINT16),
        PacketLenField("hlp_payload", None, BcPayload, length_from=lambda packet: packet.payload_len),

        ConditionalField(
            FieldLenField("sta_certificate_len", None, length_of="sta_certificate", fmt=FieldFormat.UINT16),
            lambda packet: packet.sta_certificate_present == FieldPresent.PRESENT,
        ),
        ConditionalField(
            StrLenField(
                "sta_certificate",
                b"",
                length_from=lambda packet: packet.sta_certificate_len,
            ),
            lambda packet: packet.sta_certificate_present == FieldPresent.PRESENT,
        ),
        ConditionalField(
            IntField("frame_tx_time", 0),
            lambda packet: packet.frame_tx_time_present == FieldPresent.PRESENT,
        ),
        ConditionalField(
            FrameCountField("frame_count", 0),
            lambda packet: packet.frame_count_present == FieldPresent.PRESENT,
        ),
        ConditionalField(
            StrLenField(
                "frame_signature",
                b"",
                length_from=lambda packet: FRAME_SIGNATURE_LENGTHS[packet.frame_signature_type],
            ),
            lambda packet: packet.frame_signature_type != FrameSignatureType.HLSA,
        ),
    ]

    def add_payload(self, payload: Packet) -> None:
        if isinstance(payload, BcPayload):
            self.hlp_payload = payload
            return
        super().add_payload(payload)

bind_layers(BcBase, BcUplink, action=ActionValue.EBCS_UPLINK)
