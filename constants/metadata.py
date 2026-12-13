from enum import IntEnum


class MetadataType(IntEnum):
    TX_TIME   = 0x00
    COUNT     = 0x01
    SIGNATURE = 0x02
    BSSID     = 0x03
    RSSI      = 0x04
