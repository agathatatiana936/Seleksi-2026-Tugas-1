from __future__ import annotations

COLLECTION_NAME_ALIASES = {
    "deadandcompany": "Dead & Company",
}

ARTIST_ALIASES = {
    "dead & co": "Dead & Company",
    "dead & company": "Dead & Company",
    "dead and company": "Dead & Company",
    "deadandcompany": "Dead & Company",
}

VENUE_ALIASES = {
    "citi field": "Citi Field",
    "citi-field": "Citi Field",
    "citifield": "Citi Field",
    "folsam field": "Folsom Field",
    "folsom field": "Folsom Field",
    "pnc pavillion": "PNC Pavilion",
    "pnc pavilion": "PNC Pavilion",
    "wrigley field": "Wrigley Field",
    "xfinity theater": "Xfinity Theatre",
    "xfinity theatre": "Xfinity Theatre",

    "spac": "Saratoga Performing Arts Center",
    "saratoga performing arts center": "Saratoga Performing Arts Center",
    "saratoga preforming arts center": "Saratoga Performing Arts Center",
    "saratoga springs performing arts center": (
        "Saratoga Performing Arts Center"
    ),
    "sphere": "Sphere",
    "the sphere": "Sphere",
    "great woods (a/k/a xfinity center)": "Xfinity Center",
    "xfinity center": "Xfinity Center",

    "diy unmixed tracks - hersheypark": "Hersheypark",

    "barceló maya": "Barceló Maya",
    "playing in the sand": "Barceló Maya",
    "playing in the sand/barceló maya": "Barceló Maya",
    "playing in the sand ~ barcelo maya beach resort": "Barceló Maya",

    "moon palace": "Moon Palace",
    "moon palace, cancun mexico": "Moon Palace",
}

SPECIAL_LOCATION_RULES = {
    "moon palace, cancun mexico": {
        "venue_name": "Moon Palace",
        "city": "Cancun",
        "state_or_region": None,
        "country": "Mexico",
        "parse_status": "city_country_explicit",
    },
}

MISSING_TEXT_VALUES = {
    "",
    "-",
    "—",
    "n/a",
    "na",
    "none",
    "null",
    "unknown",
}
