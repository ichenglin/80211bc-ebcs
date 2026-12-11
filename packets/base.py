from typing import ClassVar

from scapy.fields import XByteField
from scapy.layers.dot11 import Dot11Action
from scapy.packet import Packet, bind_layers

from constants.dot11 import ActionCategory


class BcBase(Packet):
    """Base EBCS layer"""

    name = "EBCS Base"
    fields_desc: ClassVar[list] = [
        XByteField("action", None)
    ]

bind_layers(Dot11Action, BcBase, category=ActionCategory.PUBLIC)