
def analyze_tracks(records, zones, fps=30):
    """
    Analyze tracked persons inside saved retail zones.

    records format:
    {
        "frame": 10,
        "time": 0.33,
        "track_id": 1,
        "bbox": [x1, y1, x2, y2]
    }
    """

    if fps <= 0:
        fps = 30

    total_visitors = set()
    zone_visitors = {zone["name"]: set() for zone in zones}
    zone_frames = {zone["name"]: {} for zone in zones}

    for record in records:
        track_id = record.get("track_id")
        bbox = record.get("bbox")

        if track_id is None or bbox is None:
            continue

        total_visitors.add(track_id)

        # Bottom-center point of the person's bounding box
        x1, y1, x2, y2 = bbox
        person_x = (x1 + x2) / 2
        person_y = y2

        for zone in zones:
            points = zone.get("points", [])

            if len(points) < 4:
                continue

            zone_x = [point[0] for point in points]
            zone_y = [point[1] for point in points]

            left, right = min(zone_x), max(zone_x)
            top, bottom = min(zone_y), max(zone_y)

            inside = (
                left <= person_x <= right
                and top <= person_y <= bottom
            )

            if inside:
                name = zone["name"]
                zone_visitors[name].add(track_id)

                if track_id not in zone_frames[name]:
                    zone_frames[name][track_id] = 0

                zone_frames[name][track_id] += 1

    zone_results = {}

    for zone in zones:
        name = zone["name"]
        visitors = zone_visitors[name]

        dwell_times = [
            frames / fps
            for frames in zone_frames[name].values()
        ]

        average_dwell = (
            sum(dwell_times) / len(dwell_times)
            if dwell_times else 0
        )

        zone_results[name] = {
            "unique_visitors": len(visitors),
            "average_dwell_seconds": round(average_dwell, 2),
            "total_dwell_seconds": round(sum(dwell_times), 2)
        }

    return {
        "total_footfall": len(total_visitors),
        "zones": zone_results
    }
