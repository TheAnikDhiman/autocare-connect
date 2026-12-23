# Fictional workshop records for console tests only.
REPAIRS = [
    ("AC-1001", "Hyundai Creta", "in_progress", 75, "AC performance testing"),
    ("AC-1002", "Maruti Suzuki Swift", "ready", 100, "Ready for collection"),
    ("AC-1003", "Honda City", "waiting", 40, "Waiting for parts"),
]


# Fictional counts per model. Brake pads are counted in sets.
PARTS = [
    (model, part, count)
    for model, counts in {
        "creta": (8, 3, 2, 0),
        "swift": (6, 0, 5, 1),
        "i20": (2, 4, 0, 2),
        "city": (3, 8, 1, 0),
        "dzire": (0, 7, 2, 3),
        "nexon": (5, 3, 0, 1),
    }.items()
    for part, count in zip(
        ("oil_filter", "air_filter", "brake_pads", "ac_filter"), counts, strict=True
    )
]
