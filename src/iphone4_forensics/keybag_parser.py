"""Parse bounded, flat historical TLV metadata without exporting key bytes."""

from xml.parsers.expat import ExpatError
import plistlib
import struct

MAX_BYTES = 1024 * 1024
NUMERIC = {b"VERS", b"TYPE", b"ITER", b"CLAS", b"WRAP", b"KTYP", b"DPIC"}
OPAQUE = {b"UUID", b"SALT", b"WPKY", b"PBKY", b"HMCK", b"DPSL"}
TYPES = {0: "system", 1: "backup", 2: "escrow", 3: "OTA"}


def inspect(path):
    with path.open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    return inspect_bytes(data)


def inspect_bytes(data):
    if len(data) > MAX_BYTES:
        raise ValueError("oversized metadata input")
    if data.startswith((b"bplist00", b"<?xml", b"<plist")):
        try:
            wrapper = plistlib.loads(data)
        except (plistlib.InvalidFileException, ValueError, RecursionError, ExpatError, OverflowError) as error:
            raise ValueError("invalid plist") from error
        if isinstance(wrapper, dict) and "_MKBPAYLOAD" in wrapper:
            payload = wrapper.get("_MKBPAYLOAD")
            iv = wrapper.get("_MKBIV")
            wipe_id = wrapper.get("_MKBWIPEID")
            if not isinstance(payload, bytes) or len(payload) < 16 or len(payload) % 16:
                raise ValueError("invalid system keybag payload")
            if not isinstance(iv, bytes) or len(iv) != 16:
                raise ValueError("invalid system keybag IV")
            if type(wipe_id) is not int:
                raise ValueError("invalid system keybag wipe identifier")
            return {"format": "systembag-plist", "type": "system",
                    "container_bytes": len(data), "iv_bytes": len(iv),
                    "payload_bytes": len(payload), "payload": "opaque",
                    "wipe_identifier": "redacted"}
        if isinstance(wrapper, dict) and isinstance(wrapper.get("KeyBagKeys"), bytes):
            return parse_data_sign(wrapper["KeyBagKeys"])
        if not isinstance(wrapper, dict) or not isinstance(wrapper.get("BackupKeyBag"), bytes):
            raise ValueError("expected a supported keybag plist")
        result = parse(wrapper["BackupKeyBag"])
        if result["type"] != "backup":
            raise ValueError("BackupKeyBag must contain a backup keybag")
        return result
    return parse(data)


def parse_data_sign(blob):
    """Inspect the DATA/SIGN envelope of a synthetic decrypted keybag plist."""
    if not blob or len(blob) > MAX_BYTES:
        raise ValueError("empty or oversized KeyBagKeys blob")
    fields = {}
    offset = 0
    while offset < len(blob):
        if len(blob) - offset < 8:
            raise ValueError("truncated DATA/SIGN header")
        tag, size = struct.unpack_from(">4sI", blob, offset)
        offset += 8
        if tag not in {b"DATA", b"SIGN"} or tag in fields:
            raise ValueError("unsupported or duplicate DATA/SIGN tag")
        if size > len(blob) - offset:
            raise ValueError("truncated DATA/SIGN value")
        fields[tag] = blob[offset:offset + size]
        offset += size
    if b"DATA" not in fields or (b"SIGN" in fields and len(fields[b"SIGN"]) != 20):
        raise ValueError("missing DATA or invalid SIGN length")
    result = parse(fields[b"DATA"])
    return {"format": "data-sign", "type": result["type"],
            "signature": "present-unverified" if b"SIGN" in fields else "absent",
            "signature_bytes": len(fields.get(b"SIGN", b"")),
            "data": result}


def parse(data):
    if not data or len(data) > MAX_BYTES:
        raise ValueError("empty or oversized metadata input")
    records = []
    offset = 0
    while offset < len(data):
        if len(data) - offset < 8:
            raise ValueError("truncated TLV header")
        tag, size = struct.unpack_from(">4sI", data, offset)
        offset += 8
        if size > len(data) - offset:
            raise ValueError("truncated TLV value")
        if tag not in NUMERIC | OPAQUE:
            raise ValueError("unsupported TLV tag or container")
        record = {"tag": tag.decode("ascii"), "length": size}
        if tag in NUMERIC:
            if size != 4:
                raise ValueError("integer TLV must be four bytes")
            record["value"] = struct.unpack_from(">I", data, offset)[0]
        elif tag == b"UUID" and size != 16:
            raise ValueError("UUID TLV must be sixteen bytes")
        records.append(record)
        offset += size
    if [record["tag"] for record in records[:2]] != ["VERS", "TYPE"]:
        raise ValueError("unsupported keybag header")
    if sum(record["tag"] in {"VERS", "TYPE"} for record in records) != 2:
        raise ValueError("duplicate header fields")
    version, kind = (record["value"] for record in records[:2])
    flags = kind & 0xC0000000
    kind &= 0x3FFFFFFF
    if version not in {3, 4, 5} or kind not in TYPES:
        raise ValueError("unsupported keybag version or type")
    return {"format": "flat-tlv", "type": TYPES[kind], "type_flags": flags, "records": records}
