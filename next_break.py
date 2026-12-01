"""Decode a next-break asset lineup carried inside a SCTE-35 segmentation descriptor (POC).

The provider announces the assets that will fill the NEXT ad break (not the
break signaled by the current message) using only standard SCTE-35 structures,
so any compliant decoder can parse the message and simply ignore the lineup:

  segmentation_descriptor (tag 0x02, "CUEI")
    segmentation_type_id   0x00  Not Indicated   (metadata only, no splice meaning)
    segmentation_upid_type 0x0D  MID             (list of UPIDs)
      UPID 0x0C MPU  format_identifier=FORMAT_ID  private_data=<asset 1>
      UPID 0x0C MPU  format_identifier=FORMAT_ID  private_data=<asset 2>
      ...

MPU private_data layout (big-endian), version 1:

  offset  size  field
  0       1     layout version (0x01)
  1       1     slot           1-based position in the next break
  2       16    asset GUID     raw 128-bit GUID
  18      4     duration       90 kHz ticks (uint32)
  22      n     name           UTF-8, runs to the end of the MPU
"""

FORMAT_ID = "CNNB"  # POC placeholder; production should use a registered SMPTE-RA identifier
LAYOUT_VERSION = 1
UPID_MPU = 0x0C
UPID_MID = 0x0D
HEADER_LEN = 22


def decode_asset(mpu):
    """Decode one MPU UPID value (threefive dict); None if it isn't a lineup entry."""
    if not isinstance(mpu, dict) or mpu.get("format_identifier") != FORMAT_ID:
        return None
    try:
        data = bytes.fromhex(mpu.get("private_data", "")[2:])
    except ValueError:
        return None
    if len(data) < HEADER_LEN or data[0] != LAYOUT_VERSION:
        return None
    return {
        "slot": data[1],
        "asset_guid": data[2:18].hex(),
        "name": data[HEADER_LEN:].decode("utf-8", errors="replace"),
        "duration": int.from_bytes(data[18:22], "big") / 90000,
    }


def annotate(parsed: dict) -> dict:
    """Add `next_break_assets` and `next_break_duration` to descriptors whose MID carries lineup MPUs."""
    for d in parsed.get("descriptors") or []:
        if d.get("segmentation_upid_type") != UPID_MID:
            continue
        assets = []
        for entry in d.get("segmentation_upid") or []:
            if isinstance(entry, dict) and entry.get("upid_type") == UPID_MPU:
                a = decode_asset(entry.get("segmentation_upid"))
                if a:
                    assets.append(a)
        if assets:
            d["next_break_assets"] = sorted(assets, key=lambda a: a["slot"])
            d["next_break_duration"] = round(sum(a["duration"] for a in assets), 6)
    return parsed
