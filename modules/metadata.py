from collections.abc import Callable

from constants.metadata import MetadataType
from fields.metadata import UplinkMetadata


def metadata_append(metadata: list[UplinkMetadata], type: MetadataType, value: Callable[[], bytes], present: bool) -> None:
    if (not present):
        return
    metadata.append(UplinkMetadata(meta_type=type, meta_value=value()))

def metadata_get(metadata: list[UplinkMetadata], type: MetadataType) -> bytes | None:
    for item in metadata:
        if (item.meta_type == type):
            return item.meta_value
    return None
