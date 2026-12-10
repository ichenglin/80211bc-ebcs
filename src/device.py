import os
import time

from dotenv import load_dotenv
from scapy.all import Dot11, Dot11Action, RadioTap, sendp

from constants.base import ActionValue
from constants.dot11 import ActionCategory, Dot11Type, ManagementSubtype
from constants.mac import MAC_BC_HEADER, MAC_BROADCAST
from constants.uplink import FieldPresent, FrameSignatureType
from packets.base import BcBase
from packets.hlp import HlpPayload
from packets.uplink import BcUplink

load_dotenv()

def device_main() -> None:
    interface = os.getenv("DEVICE_INTERFACE")
    mac       = os.getenv("DEVICE_MAC")
    stream    = os.getenv("DEVICE_STREAM")
    frame     = (
        RadioTap() /
        Dot11(
            type   =Dot11Type.MANAGEMENT,
            subtype=ManagementSubtype.ACTION,
            addr1  =MAC_BROADCAST,              # group address
            addr2  =mac,                        # sender STA mac
            addr3  =f"{MAC_BC_HEADER}:{stream}" # EBCS content mac address
        ) /
        Dot11Action(category=ActionCategory.PUBLIC)   /
        BcBase     (action  =ActionValue.EBCS_UPLINK) /
        BcUplink(
            uri                  =b"localhost:1112",
            frame_tx_time_present=FieldPresent.PRESENT,
            frame_tx_time        =int(time.time()),
            frame_count_present  =FieldPresent.PRESENT,
            frame_count          =1,
            frame_signature_type =FrameSignatureType.HLSA
        ) /
        HlpPayload(
            identifier=mac,
            stations=[]
        )
    )
    frame.show2()
    sendp(frame, iface=interface, verbose=False)

if __name__ == "__main__":
    device_main()
