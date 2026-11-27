
import re
import json
from datetime import datetime, timezone

# EZMBAI Intelligent Diagnostics Engine
# Version 0.4.0

ERROR_PATTERNS = {

    "Python Exception": [
        r"Traceback",
        r"ValueError",
        r"TypeError",
        r"RuntimeError",
        r"AttributeError"
    ],

    "Missing Dependency": [
        r"ModuleNotFoundError",
        r"ImportError",
        r"No module named",
        r"unrecognized engine"
    ],

    "Network Error": [
        r"ConnectionError",
        r"Connection refused",
        r"Connection reset",
        r"TimeoutError",
        r"timed out",
        r"DNS resolution"
    ],

    "Authentication Error": [
        r"\b401\b",
        r"\b403\b",
        r"Unauthorized",
        r"Forbidden",
        r"Authentication failed",
        r"Invalid API key"
    ],

    "Resource Not Found": [
        r"\b404\b",
        r"Not Found",
        r"FileNotFoundError"
    ],

    "Server Error": [
        r"\b500\b",
        r"\b502\b",
        r"\b503\b",
        r"\b504\b",
        r"Internal Server Error"
    ],

    "Permission Error": [
        r"Permission denied",
        r"PermissionError",
        r"readonly database",
        r"Access denied"
    ],

    "Meteorological Data Error": [
        r"GRIB",
        r"BUFR",
        r"NetCDF",
        r"ecCodes",
        r"cfgrib",
        r"xarray",
        r"ECCODES ERROR"
    ],

    "Storage Error": [
        r"No space left",
        r"Disk quota exceeded",
        r"Input/output error"
    ],

    "Memory Error": [
        r"MemoryError",
        r"Out of memory",
        r"OOM"
    ]
}


def sanitize_text(text):

    patterns = [
        (
            r"(?i)(authorization\s*:\s*bearer\s+)\S+",
            r"\1[REDACTED]"
        ),
        (
            r"(?i)((?:api[_-]?key|password|token|secret)"
            r"\s*[:=]\s*)[^\s,;]+",
            r"\1[REDACTED]"
        ),
        (
            r"\bsk-[A-Za-z0-9_-]{10,}",
            "[REDACTED_API_KEY]"
        )
    ]

    for pattern, replacement in patterns:
        text = re.sub(
            pattern,
            replacement,
            text
        )

    return text


def classify_errors(text):

    detected = []

    for category, patterns in ERROR_PATTERNS.items():

        matches = []

        for pattern in patterns:

            if re.search(
                pattern,
                text,
                re.IGNORECASE
            ):
                matches.append(pattern)

        if matches:

            detected.append({
                "category": category,
                "matched_patterns": matches,
                "match_count": len(matches)
            })

    return detected


def extract_error_lines(text):

    keywords = (
        r"error|exception|failed|fatal|"
        r"warning|denied|traceback|"
        r"timeout|refused|not found|"
        r"\b[45]\d{2}\b"
    )

    results = []

    for number, line in enumerate(
        text.splitlines(), 1
    ):

        if re.search(
            keywords,
            line,
            re.IGNORECASE
        ):

            results.append({
                "line": number,
                "message": line.strip()[:1000]
            })

    return results[:100]


def analyze_diagnostics(text):

    sanitized = sanitize_text(text)

    categories = classify_errors(sanitized)

    error_lines = extract_error_lines(sanitized)

    http_codes = sorted(set(
        re.findall(
            r"\b[45]\d{2}\b",
            sanitized
        )
    ))

    return {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "total_lines": len(
            sanitized.splitlines()
        ),

        "total_characters": len(sanitized),

        "detected_categories": categories,

        "possible_http_status_codes": http_codes,

        "error_lines": error_lines,

        "sanitized_text": sanitized
    }


# Standalone test

if __name__ == "__main__":

    test_log = """
    Ubuntu Linux - EZMBAI Test

    ERROR: HTTP 404 Not Found
    ECMWF Open Data request failed.

    Traceback (most recent call last):
    ValueError: unrecognized engine cfgrib

    WARNING: Connection timed out

    API_KEY=sk-example-secret-test123

    ERROR: Permission denied
    """

    result = analyze_diagnostics(test_log)

    print("=" * 60)
    print("EZMBAI Intelligent Diagnostics Engine")
    print("Version 0.4.0")
    print("=" * 60)

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))

    print("=" * 60)
    print("Diagnostics completed.")
