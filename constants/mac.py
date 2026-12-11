MAC_BROADCAST = "FF:FF:FF:FF:FF:FF"
MAC_BC_HEADER = "01:0F:AC"
MAC_BC_FILTER = " and ".join([  # noqa: FLY002
    "type mgt",
    "link[link[2] + (link[3] << 8) + 16:2] = 0x010F",
    "link[link[2] + (link[3] << 8) + 18:1] = 0xAC"
])

MAC_PATTERN = r"^[\da-fA-F]{2}(?::[\da-fA-F]{2}){5}$"