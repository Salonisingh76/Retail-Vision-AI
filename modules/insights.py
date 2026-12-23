
def generate_insights(results):

    zones = results.get("zones", {})
    total_footfall = results.get("total_footfall", 0)

    insights = []

    if not zones:
        return {
            "summary": "No zone data is available.",
            "insights": []
        }

    active_zones = {
        name: data
        for name, data in zones.items()
        if data.get("unique_visitors", 0) > 0
    }

    # ----------------------------------
    # OVERALL SUMMARY
    # ----------------------------------

    if total_footfall == 0:

        summary = (
            "No visitors were successfully tracked. "
            "Check video quality, camera placement and detection settings."
        )

    else:

        summary = (
            f"The system tracked {total_footfall} unique person IDs "
            f"across {len(zones)} retail zones."
        )

    # ----------------------------------
    # BUSIEST ZONE
    # ----------------------------------

    if active_zones:

        busiest_zone = max(
            active_zones.items(),
            key=lambda item: item[1]["unique_visitors"]
        )

        name, data = busiest_zone

        insights.append({
            "type": "Traffic",
            "title": "Busiest Retail Zone",
            "message": (
                f"{name} recorded the highest number of unique visitors: "
                f"{data['unique_visitors']}."
            ),
            "recommendation": (
                "Review staff allocation, customer movement and available "
                "space in this area."
            )
        })

    # ----------------------------------
    # HIGHEST DWELL TIME
    # ----------------------------------

    zones_with_dwell = {
        name: data
        for name, data in active_zones.items()
        if data.get("average_dwell_seconds", 0) > 0
    }

    if zones_with_dwell:

        highest_dwell = max(
            zones_with_dwell.items(),
            key=lambda item: item[1]["average_dwell_seconds"]
        )

        name, data = highest_dwell

        insights.append({
            "type": "Engagement",
            "title": "Highest Average Dwell Time",
            "message": (
                f"{name} recorded an average dwell time of "
                f"{data['average_dwell_seconds']} seconds."
            ),
            "recommendation": (
                "Review product placement and customer flow in this zone. "
                "Longer dwell time may indicate engagement or congestion; "
                "the video metrics alone cannot determine which."
            )
        })

    # ----------------------------------
    # LOW ACTIVITY ZONES
    # ----------------------------------

    inactive_zones = [
        name
        for name, data in zones.items()
        if data.get("unique_visitors", 0) == 0
    ]

    if inactive_zones:

        insights.append({
            "type": "Warning",
            "title": "Zones With No Recorded Visitors",
            "message": (
                "No tracked visitors were recorded in: "
                + ", ".join(inactive_zones)
                + "."
            ),
            "recommendation": (
                "Check zone placement, camera coverage and whether "
                "customers actually visited these areas."
            )
        })

    # ----------------------------------
    # MULTI-ZONE ACTIVITY
    # ----------------------------------

    if len(active_zones) >= 2:

        insights.append({
            "type": "Traffic Distribution",
            "title": "Multiple Zones Have Visitor Activity",
            "message": (
                f"{len(active_zones)} out of {len(zones)} zones "
                "recorded visitor activity."
            ),
            "recommendation": (
                "Compare zone-wise visitor counts and dwell times "
                "to understand how customer activity is distributed."
            )
        })

    # ----------------------------------
    # FINAL RESULT
    # ----------------------------------

    return {
        "summary": summary,
        "insights": insights
    }
