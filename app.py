"""SCTE-35 Inspector — paste a base64 or hex SCTE-35 message, get a structured breakdown."""
from flask import Flask, render_template, request, jsonify
from threefive import Cue
import re

import next_break

app = Flask(__name__)

APP_VERSION = "1.1.0"


def pts_to_hms(pts_seconds: float) -> str:
    """Convert PTS seconds (base 90kHz result) to HH:MM:SS.mmm string."""
    if pts_seconds is None:
        return None
    total_ms = int(round(pts_seconds * 1000))
    h, r = divmod(total_ms, 3600 * 1000)
    m, r = divmod(r, 60 * 1000)
    sec, ms = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d}.{ms:03d}"


def pts_seconds_to_90k(pts_seconds: float) -> int:
    """Convert back to 90kHz ticks."""
    if pts_seconds is None:
        return None
    return int(round(pts_seconds * 90000))


def pts_90k_to_48k(ticks_90k: int) -> int:
    """CNBC/Uplynk convention: 90kHz base to 48kHz base via * 8 // 15 (integer math)."""
    if ticks_90k is None:
        return None
    return ticks_90k * 8 // 15


def enrich_pts(seconds: float) -> dict:
    """Return {seconds, hms, ticks_90k, ticks_48k} for a PTS value in seconds."""
    if seconds is None:
        return None
    ticks_90k = pts_seconds_to_90k(seconds)
    return {
        "seconds": seconds,
        "hms": pts_to_hms(seconds),
        "ticks_90k": ticks_90k,
        "ticks_48k": pts_90k_to_48k(ticks_90k),
    }


# Fields that hold PTS values in seconds (per threefive)
PTS_FIELDS = {"pts_time", "pts_adjustment", "pts_time_end", "splice_time"}
# Duration fields (also in seconds) get the same treatment
DURATION_FIELDS = {"break_duration", "segmentation_duration", "duration", "next_break_duration"}


def add_timing_adjuncts(parsed: dict) -> dict:
    """Walk parsed dict and add _timing sibling keys for any PTS/duration field."""
    def walk(node):
        if isinstance(node, dict):
            for k in list(node.keys()):
                if k in PTS_FIELDS or k in DURATION_FIELDS:
                    v = node[k]
                    if isinstance(v, (int, float)) and v is not None:
                        node[f"{k}_timing"] = enrich_pts(float(v))
                walk(node[k])
        elif isinstance(node, list):
            for item in node:
                walk(item)
    walk(parsed)
    return parsed


# SCTE-35 segmentation_type_id reference (common ones — full list is in the spec, this covers 99% of real-world use)
SEG_TYPE_IDS = {
    0x00: ("Not Indicated", "Reserved / no meaning"),
    0x01: ("Content Identification", "Marks a piece of content for identification"),
    0x10: ("Program Start", "Beginning of a program"),
    0x11: ("Program End", "End of a program"),
    0x12: ("Program Early Termination", "Program ended early"),
    0x13: ("Program Breakaway", "Programming interrupted"),
    0x14: ("Program Resumption", "Programming resumed after breakaway"),
    0x15: ("Program Runover Planned", "Program runs long as planned"),
    0x16: ("Program Runover Unplanned", "Program runs long unexpectedly"),
    0x17: ("Program Overlap Start", "Overlapping program starts"),
    0x18: ("Program Blackout Override", "Blackout override"),
    0x19: ("Program Start – In Progress", "Program starts, join in progress"),
    0x20: ("Chapter Start", "Chapter marker"),
    0x21: ("Chapter End", "End of chapter"),
    0x22: ("Break Start", "Ad break begins"),
    0x23: ("Break End", "Ad break ends"),
    0x24: ("Opening Credit Start", "Opening credits begin"),
    0x25: ("Opening Credit End", "Opening credits end"),
    0x26: ("Closing Credit Start", "Closing credits begin"),
    0x27: ("Closing Credit End", "Closing credits end"),
    0x30: ("Provider Advertisement Start", "Provider-inserted ad begins"),
    0x31: ("Provider Advertisement End", "Provider-inserted ad ends"),
    0x32: ("Distributor Advertisement Start", "Distributor-inserted ad begins"),
    0x33: ("Distributor Advertisement End", "Distributor-inserted ad ends"),
    0x34: ("Provider Placement Opportunity Start", "Provider ad slot opens"),
    0x35: ("Provider Placement Opportunity End", "Provider ad slot closes"),
    0x36: ("Distributor Placement Opportunity Start", "Distributor ad slot opens"),
    0x37: ("Distributor Placement Opportunity End", "Distributor ad slot closes"),
    0x38: ("Provider Overlay Placement Opportunity Start", "Overlay ad slot opens (provider)"),
    0x39: ("Provider Overlay Placement Opportunity End", "Overlay ad slot closes (provider)"),
    0x3A: ("Distributor Overlay Placement Opportunity Start", "Overlay ad slot opens (distributor)"),
    0x3B: ("Distributor Overlay Placement Opportunity End", "Overlay ad slot closes (distributor)"),
    0x40: ("Unscheduled Event Start", "Unscheduled event begins"),
    0x41: ("Unscheduled Event End", "Unscheduled event ends"),
    0x50: ("Network Start", "Network signal start"),
    0x51: ("Network End", "Network signal end"),
}

# A few classic SCTE-35 examples for the dropdown
EXAMPLES = {
    "cue_out_splice_insert": {
        "label": "CUE-OUT (splice_insert, 60s break)",
        "value": "/DAvAAAAAAAAAP/wFAUAAAABf+//CXVCAf4AUmXAAAAAAAAKAAhDVUVJAAAAAjeM7cA=",
    },
    "program_start_time_signal": {
        "label": "Program Start (time_signal + segmentation)",
        "value": "/DA0AAAAAAAA///wBQb+cr0AUAAeAhxDVUVJSAAAjn/PAAGlmbAICAAAAAAsoKGKNAIAAOM3zg8=",
    },
    "provider_ad_start": {
        "label": "Provider Ad Start (segmentation type 0x30)",
        "value": "/DBIAAAAAAAA///wBQb+ek2ItgAyAhdDVUVJSAAAGH+fCAgAAAAALKChijUCAAIXQ1VFSUgAABl/nwgIAAAAACygoYo0AgAAoxc+5g==",
    },
}


def normalize_input(raw: str) -> str:
    """Clean up input — strip whitespace, handle 0x prefix, tolerate line breaks."""
    s = raw.strip()
    # Remove common wrappers
    s = re.sub(r"^0x", "", s, flags=re.IGNORECASE)
    # If it looks like hex (only 0-9a-f, even length), keep as hex; threefive accepts both
    s = re.sub(r"\s+", "", s)
    return s


@app.route("/")
def index():
    return render_template("index.html", examples=EXAMPLES, version=APP_VERSION)


@app.route("/parse", methods=["POST"])
def parse():
    raw = request.json.get("message", "")
    cleaned = normalize_input(raw)
    if not cleaned:
        return jsonify({"error": "Empty input"}), 400
    try:
        cue = Cue(cleaned)
        cue.decode()
        data = cue.get()  # returns dict
        data = next_break.annotate(data)
        data = add_timing_adjuncts(data)
        return jsonify({"ok": True, "parsed": data, "input_length": len(cleaned)})
    except Exception as e:
        return jsonify({"error": f"Failed to parse: {type(e).__name__}: {e}"}), 400


@app.route("/seg_types")
def seg_types():
    return jsonify({f"0x{k:02x}": {"name": v[0], "description": v[1]} for k, v in SEG_TYPE_IDS.items()})


@app.route("/healthz")
def healthz():
    return jsonify({"ok": True, "version": APP_VERSION})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
