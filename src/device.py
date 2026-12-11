import os
import time

from dotenv import load_dotenv
from scapy.layers.dot11 import Dot11, Dot11Action, RadioTap
from scapy.sendrecv import sendp

from constants.base import ActionValue
from constants.dot11 import ActionCategory, Dot11Type, ManagementSubtype
from constants.mac import MAC_BC_HEADER, MAC_BROADCAST
from constants.uplink import FieldPresent, FrameSignatureType
from fields.station import UplinkStation
from packets.base import BcBase
from packets.payload import BcPayload
from packets.uplink import BcUplink

load_dotenv()

interface = os.getenv("DEVICE_INTERFACE")
mac       = os.getenv("DEVICE_MAC")
stream    = os.getenv("DEVICE_STREAM")

def device_main() -> None:
    frame = (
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
        BcPayload(
            identifier=mac,
            stations=[
                UplinkStation(
                    bssid="11:22:33:44:55:66",
                    rssi=-50
                )
            ]
        )
    )
    frame.show2()
    sendp(frame, iface=interface, verbose=False)

if __name__ == "__main__":
    device_main()
