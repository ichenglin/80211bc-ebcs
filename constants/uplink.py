from enum import IntEnum


class FrameSignatureType(IntEnum):
    HLSA            = 0x0
    RSASSA_PSS_2048 = 0x1
    RSASSA_PSS_4096 = 0x2
    ECDSA_P256      = 0x3
    ECDSA_P521      = 0x4

class FieldPresent(IntEnum):
    ABSENT  = 0x0
    PRESENT = 0x1

FRAME_SIGNATURE_LENGTHS = {
    FrameSignatureType.HLSA:            0,
    FrameSignatureType.RSASSA_PSS_2048: 256,
    FrameSignatureType.RSASSA_PSS_4096: 512
    # TODO: ECDSA_P256 and ECDSA_P521 are variable length
}
