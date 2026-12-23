
from modules.processing import RetailProcessor
from modules.analytics import analyze_tracks

processor = RetailProcessor()

video_path = "test_video.mp4"

print("Extracting tracking data...")

records, fps = processor.extract_tracking_data(video_path)

print("Total tracking records:", len(records))
print("Video FPS:", fps)

# Temporary test zones
zones = [
    {
        "name": "Entrance",
        "points": [[100, 100], [400, 100], [400, 500], [100, 500]]
    }
]

results = analyze_tracks(records, zones, fps)

print("\nRETAIL ANALYTICS RESULTS")
print("------------------------")
print("Total Footfall:", results["total_footfall"])

for zone, data in results["zones"].items():
    print("\nZone:", zone)
    print("Unique Visitors:", data["unique_visitors"])
    print("Average Dwell Time:", data["average_dwell_seconds"], "seconds")
    print("Total Dwell Time:", data["total_dwell_seconds"], "seconds")
