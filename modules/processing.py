
import cv2
import numpy as np
from ultralytics import YOLO


class RetailProcessor:

    def __init__(self):
        self.model = YOLO("yolov8n.pt")

    def process_video(self, video_path):
        """Display live person detection and tracking."""

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            raise ValueError("Unable to open video")

        try:
            while cap.isOpened():
                success, frame = cap.read()

                if not success:
                    break

                results = self.model.track(
                    frame,
                    persist=True,
                    tracker="bytetrack.yaml",
                    classes=[0],
                    conf=0.25,
                    verbose=False
                )

                annotated_frame = results[0].plot()

                cv2.imshow(
                    "Retail Vision AI - Detection",
                    annotated_frame
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

        finally:
            cap.release()
            cv2.destroyAllWindows()

    def extract_tracking_data(
        self,
        video_path,
        confidence=0.25,
        frame_skip=1
    ):
        """Extract person tracking records."""

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            raise ValueError("Unable to open video")

        fps = cap.get(cv2.CAP_PROP_FPS)

        if not fps or fps <= 0:
            fps = 30.0

        frame_skip = max(1, int(frame_skip))
        confidence = max(0.01, min(float(confidence), 1.0))

        records = []
        frame_index = 0

        try:
            while cap.isOpened():

                success, frame = cap.read()

                if not success:
                    break

                if frame_index % frame_skip == 0:

                    results = self.model.track(
                        frame,
                        persist=True,
                        tracker="bytetrack.yaml",
                        classes=[0],
                        conf=confidence,
                        verbose=False
                    )

                    result = results[0]

                    if (
                        result.boxes is not None
                        and result.boxes.id is not None
                    ):

                        boxes = result.boxes.xyxy.cpu().tolist()
                        track_ids = (
                            result.boxes.id.int().cpu().tolist()
                        )

                        for bbox, track_id in zip(boxes, track_ids):

                            records.append({
                                "frame": frame_index,
                                "time": round(frame_index / fps, 3),
                                "track_id": int(track_id),
                                "bbox": [
                                    float(value) for value in bbox
                                ]
                            })

                frame_index += 1

        finally:
            cap.release()

        return records, fps

    def generate_annotated_video(
        self,
        video_path,
        output_path,
        zones=None,
        confidence=0.25
    ):
        """
        Generate an MP4 with person detection,
        tracking IDs and retail zone overlays.
        Processes every frame for smooth output.
        """

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            raise ValueError("Unable to open input video")

        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        if not fps or fps <= 0:
            fps = 30.0

        if width <= 0 or height <= 0:
            cap.release()
            raise ValueError("Invalid video dimensions")

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        writer = cv2.VideoWriter(
            output_path,
            fourcc,
            fps,
            (width, height)
        )

        if not writer.isOpened():
            cap.release()
            raise ValueError("Unable to create output MP4 video")

        frame_index = 0
        confidence = max(0.01, min(float(confidence), 1.0))

        try:
            while cap.isOpened():

                success, frame = cap.read()

                if not success:
                    break

                results = self.model.track(
                    frame,
                    persist=True,
                    tracker="bytetrack.yaml",
                    classes=[0],
                    conf=confidence,
                    verbose=False
                )

                annotated_frame = results[0].plot()

                # Draw saved retail zones
                for zone in zones or []:

                    points = zone.get("points", [])

                    if len(points) < 3:
                        continue

                    polygon = np.array(
                        points,
                        dtype=np.int32
                    ).reshape((-1, 1, 2))

                    cv2.polylines(
                        annotated_frame,
                        [polygon],
                        isClosed=True,
                        color=(255, 180, 0),
                        thickness=3
                    )

                    label_x = max(0, int(points[0][0]))
                    label_y = max(25, int(points[0][1]) - 10)

                    cv2.putText(
                        annotated_frame,
                        zone.get("name", "Zone"),
                        (label_x, label_y),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (255, 180, 0),
                        2,
                        cv2.LINE_AA
                    )

                # Add project label
                cv2.putText(
                    annotated_frame,
                    "RETAIL VISION AI",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA
                )

                writer.write(annotated_frame)
                frame_index += 1

        finally:
            cap.release()
            writer.release()

        if frame_index == 0:
            raise ValueError("No frames were processed.")

        return {
            "output_path": output_path,
            "frames_processed": frame_index,
            "fps": fps,
            "width": width,
            "height": height
        }
