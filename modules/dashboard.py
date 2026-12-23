
import streamlit as st
import cv2
import tempfile
import os
import json
import hashlib

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from PIL import Image
from streamlit_drawable_canvas import st_canvas

from modules.processing import RetailProcessor
from modules.analytics import analyze_tracks
from modules.insights import generate_insights
from modules.report_generator import generate_pdf_report


# ==================================================
# SESSION STATE
# ==================================================

def initialize_session_state():

    defaults = {
        "retail_zones": [],
        "analysis_results": None,
        "tracking_records": [],
        "video_fps": 30,
        "analysis_settings": {},
        "video_signature": None,
        "video_path": None,
        "video_frame": None,
        "canvas_version": 0,
        "annotated_video_path": None
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


# ==================================================
# DARK ANALYTICS THEME
# ==================================================

def apply_dark_theme():

    st.markdown("""
    <style>

    .stApp {
        background: #0B1120;
        color: #E2E8F0;
    }

    [data-testid="stHeader"] {
        background: rgba(11, 17, 32, 0.95);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    /* Sidebar */

    [data-testid="stSidebar"] {
        background: #111827;
        border-right: 1px solid #263449;
    }

    [data-testid="stSidebar"] * {
        color: #E2E8F0;
    }

    /* Headings */

    h1, h2, h3 {
        color: #F8FAFC !important;
        font-weight: 700 !important;
    }

    p, label {
        color: #CBD5E1;
    }

    /* KPI Cards */

    [data-testid="stMetric"] {
        background: linear-gradient(
            145deg,
            #172338,
            #111C2F
        );
        border: 1px solid #263B56;
        padding: 20px;
        border-radius: 14px;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
    }

    [data-testid="stMetricValue"] {
        color: #38BDF8 !important;
        font-weight: 700;
    }

    /* Buttons */

    .stButton > button,
    .stDownloadButton > button {
        background: #2563EB;
        color: white;
        border: none;
        border-radius: 9px;
        padding: 9px 18px;
        font-weight: 600;
        transition: 0.2s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: #0EA5E9;
        color: white;
        border: none;
    }

    /* Inputs */

    input, textarea {
        background: #172338 !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }

    [data-baseweb="select"] > div {
        background: #172338;
        color: #F8FAFC;
        border-color: #334155;
    }

    /* Dataframes */

    [data-testid="stDataFrame"] {
        border: 1px solid #263449;
        border-radius: 10px;
        overflow: hidden;
    }

    /* Expanders */

    [data-testid="stExpander"] {
        background: #111C2F;
        border: 1px solid #263449;
        border-radius: 10px;
    }

    /* Containers */

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #263449;
        border-radius: 12px;
    }

    /* Dividers */

    hr {
        border-color: #263449 !important;
    }

    /* Alerts */

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    /* Sidebar navigation */

    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 8px;
    }

    [data-testid="stSidebar"] [role="radio"] {
        padding: 10px;
        border-radius: 8px;
    }

    /* Captions */

    .stCaption {
        color: #94A3B8 !important;
    }

    /* Slider */

    [data-testid="stSlider"] {
        color: #38BDF8;
    }

    </style>
    """, unsafe_allow_html=True)


# ==================================================
# PLOTLY DARK THEME
# ==================================================

def apply_plotly_theme(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color="#E2E8F0",
            family="Arial"
        ),
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=30
        )
    )

    return fig


# ==================================================
# YOLO PROCESSOR
# ==================================================

@st.cache_resource
def get_processor():

    return RetailProcessor()


# ==================================================
# VIDEO UPLOAD AND STORAGE
# ==================================================

def prepare_video(uploaded_file):

    video_bytes = uploaded_file.getvalue()

    signature = hashlib.md5(
        video_bytes
    ).hexdigest()

    if signature != st.session_state.video_signature:

        old_path = st.session_state.video_path

        if old_path and os.path.exists(old_path):
            try:
                os.remove(old_path)
            except OSError:
                pass

        old_output = st.session_state.get(
            "annotated_video_path"
        )

        if old_output and os.path.exists(old_output):
            try:
                os.remove(old_output)
            except OSError:
                pass

        suffix = os.path.splitext(
            uploaded_file.name
        )[1]

        if not suffix:
            suffix = ".mp4"

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_file:

            temp_file.write(video_bytes)
            video_path = temp_file.name

        st.session_state.video_signature = signature
        st.session_state.video_path = video_path
        st.session_state.retail_zones = []
        st.session_state.analysis_results = None
        st.session_state.tracking_records = []
        st.session_state.analysis_settings = {}
        st.session_state.annotated_video_path = None
        st.session_state.video_frame = None
        st.session_state.canvas_version = 0

    return st.session_state.video_path


# ==================================================
# PAGE NAVIGATION
# ==================================================

def render_dashboard():

    initialize_session_state()

    apply_dark_theme()

    st.sidebar.markdown(
        """
        <div style="padding:10px 0 20px 0;">
            <h2 style="color:#38BDF8;margin-bottom:0;">
                🛒 Retail Vision AI
            </h2>
            <p style="color:#94A3B8;font-size:13px;">
                Intelligent Retail Analytics
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    pages = [
        "Intelligent Hub",
        "Model Architecture",
        "Processing Studio",
        "Analytics Dashboard",
        "AI Insights",
        "Data Logs"
    ]

    selected_page = st.sidebar.radio(
        "NAVIGATION",
        pages
    )

    st.sidebar.divider()

    st.sidebar.markdown(
        """
        <div style="
            background:#172338;
            padding:12px;
            border-radius:10px;
            border:1px solid #263B56;
        ">
            <p style="color:#38BDF8;font-weight:600;">
                SYSTEM STATUS
            </p>
            <p style="font-size:13px;color:#CBD5E1;">
                ● Dashboard Active
            </p>
            <p style="font-size:12px;color:#94A3B8;">
                YOLOv8 + ByteTrack
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if selected_page == "Intelligent Hub":
        show_home()

    elif selected_page == "Model Architecture":
        show_architecture()

    elif selected_page == "Processing Studio":
        show_processing()

    elif selected_page == "Analytics Dashboard":
        show_analytics()

    elif selected_page == "AI Insights":
        show_insights()

    elif selected_page == "Data Logs":
        show_logs()


# ==================================================
# PAGE 1: INTELLIGENT HUB
# ==================================================

def show_home():

    st.title("🛒 Retail Vision AI")

    st.subheader(
        "Intelligent Retail Analytics Platform"
    )

    st.write(
        """
        Retail Vision AI converts CCTV footage into
        useful retail business insights using computer
        vision, object detection and object tracking.
        """
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("AI Detection", "YOLOv8")
    col2.metric("Object Tracking", "ByteTrack")
    col3.metric("Analytics", "Computer Vision")

    st.divider()

    st.subheader("Platform Features")

    feature_col1, feature_col2 = st.columns(2)

    with feature_col1:

        st.markdown(
            """
            ### 🎯 Person Detection

            - Detect people in CCTV footage.
            - Track people using anonymous IDs.
            - Analyse customer movement.

            ### 📍 Zone Analytics

            - Define custom retail zones.
            - Calculate zone-wise visitor counts.
            - Estimate customer dwell time.
            """
        )

    with feature_col2:

        st.markdown(
            """
            ### 🔥 Visual Analytics

            - Customer heatmaps.
            - Movement trajectories.
            - Traffic comparison charts.

            ### 📊 Business Insights

            - Rule-based AI insights.
            - Retail performance reports.
            - Downloadable PDF reports.
            - Annotated video output.
            """
        )

    st.divider()

    st.subheader("Privacy")

    st.success(
        "The system uses anonymous tracking IDs. "
        "It does not perform facial recognition."
    )


# ==================================================
# PAGE 2: MODEL ARCHITECTURE
# ==================================================

def show_architecture():

    st.title("🧠 Model Architecture")

    st.write(
        "The system follows a computer vision pipeline "
        "to convert video footage into retail analytics."
    )

    st.markdown(
        """
        ### Processing Workflow

        1. CCTV video upload.
        2. Video frame extraction using OpenCV.
        3. Person detection using YOLO.
        4. Object tracking using ByteTrack.
        5. Retail zone analysis.
        6. Footfall and dwell-time calculation.
        7. Heatmap and trajectory generation.
        8. Business insights and PDF reporting.
        9. Annotated video generation.
        """
    )

    st.divider()

    st.subheader("Technology Stack")

    technologies = {
        "Technology": [
            "Python",
            "OpenCV",
            "YOLOv8",
            "ByteTrack",
            "Streamlit",
            "NumPy",
            "Pandas",
            "Plotly",
            "ReportLab"
        ],
        "Purpose": [
            "Core programming language",
            "Video processing",
            "Person detection",
            "Object tracking",
            "Dashboard interface",
            "Numerical operations",
            "Data analysis",
            "Interactive charts",
            "PDF report generation"
        ]
    }

    st.dataframe(
        pd.DataFrame(technologies),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Detection Model")

    st.info(
        "The project currently uses YOLOv8 Nano "
        "(yolov8n.pt) for person detection."
    )


# ==================================================
# PAGE 3: PROCESSING STUDIO
# ==================================================

def show_processing():

    st.title("🎥 Processing Studio")

    st.write(
        "Upload a CCTV video, define retail zones "
        "and start customer movement analysis."
    )

    uploaded_file = st.file_uploader(
        "Upload CCTV Video",
        type=["mp4", "avi", "mov", "mkv"]
    )

    if uploaded_file is None:

        st.info(
            "Upload a video to begin processing."
        )

        return

    try:

        temp_path = prepare_video(uploaded_file)

    except Exception as error:

        st.error(f"Video upload error: {error}")
        return

    # ----------------------------------------------
    # READ VIDEO FRAME
    # ----------------------------------------------

    if st.session_state.video_frame is None:

        cap = cv2.VideoCapture(temp_path)

        success, frame = cap.read()

        cap.release()

        if not success:

            st.error(
                "Unable to read the uploaded video."
            )

            return

        st.session_state.video_frame = frame

    original_frame = st.session_state.video_frame

    original_height, original_width = (
        original_frame.shape[:2]
    )

    st.success(
        f"Video loaded successfully: {uploaded_file.name}"
    )

    st.caption(
        f"Resolution: {original_width} × {original_height}"
    )

    st.divider()

    # ----------------------------------------------
    # ZONE MAPPING
    # ----------------------------------------------

    st.subheader("📍 Retail Zone Mapping")

    st.write(
        "Enter a zone name and draw a rectangle "
        "over the video frame."
    )

    max_canvas_width = 900

    scale = min(
        max_canvas_width / original_width,
        600 / original_height,
        1.0
    )

    canvas_width = int(original_width * scale)
    canvas_height = int(original_height * scale)

    resized_frame = cv2.resize(
        original_frame,
        (canvas_width, canvas_height)
    )

    rgb_frame = cv2.cvtColor(
        resized_frame,
        cv2.COLOR_BGR2RGB
    )

    background_image = Image.fromarray(rgb_frame)

    zone_name = st.text_input(
        "Zone Name",
        placeholder="Example: Entrance, Checkout, Food Section"
    )

    canvas_result = st_canvas(
        fill_color="rgba(0, 150, 255, 0.15)",
        stroke_width=3,
        stroke_color="#0096FF",
        background_image=background_image,
        update_streamlit=True,
        height=canvas_height,
        width=canvas_width,
        drawing_mode="rect",
        key=f"zone_canvas_{st.session_state.canvas_version}"
    )

    # ----------------------------------------------
    # SAVE DRAWN ZONE
    # ----------------------------------------------

    if st.button(
        "➕ Save Drawn Zone",
        use_container_width=True
    ):

        if not zone_name.strip():

            st.warning(
                "Please enter a zone name first."
            )

        elif (
            canvas_result.json_data is None
            or not canvas_result.json_data.get("objects")
        ):

            st.warning(
                "Please draw a rectangle on the frame."
            )

        else:

            rectangle = (
                canvas_result.json_data["objects"][-1]
            )

            left = rectangle.get("left", 0)
            top = rectangle.get("top", 0)
            width = rectangle.get("width", 0)
            height = rectangle.get("height", 0)

            object_scale_x = rectangle.get("scaleX", 1)
            object_scale_y = rectangle.get("scaleY", 1)

            x1 = left * original_width / canvas_width
            y1 = top * original_height / canvas_height

            x2 = (
                (left + width * object_scale_x)
                * original_width / canvas_width
            )

            y2 = (
                (top + height * object_scale_y)
                * original_height / canvas_height
            )

            x1 = max(0, min(x1, original_width))
            x2 = max(0, min(x2, original_width))
            y1 = max(0, min(y1, original_height))
            y2 = max(0, min(y2, original_height))

            if x2 <= x1 or y2 <= y1:

                st.warning(
                    "Invalid rectangle. Draw a larger zone."
                )

            elif any(
                zone["name"].lower() == zone_name.strip().lower()
                for zone in st.session_state.retail_zones
            ):

                st.warning(
                    "A zone with this name already exists."
                )

            else:

                st.session_state.retail_zones.append({
                    "name": zone_name.strip(),
                    "points": [
                        [x1, y1],
                        [x2, y1],
                        [x2, y2],
                        [x1, y2]
                    ]
                })

                st.session_state.canvas_version += 1

                st.success(
                    f"Zone '{zone_name}' saved successfully."
                )

                st.rerun()

    # ----------------------------------------------
    # DISPLAY SAVED ZONES
    # ----------------------------------------------

    zones = st.session_state.retail_zones

    if zones:

        st.subheader("Saved Retail Zones")

        for index, zone in enumerate(zones):

            col1, col2 = st.columns([4, 1])

            col1.write(
                f"**{index + 1}. {zone['name']}**"
            )

            if col2.button(
                "Remove",
                key=f"remove_zone_{index}"
            ):

                st.session_state.retail_zones.pop(index)
                st.rerun()

        zones_json = json.dumps(
            zones,
            indent=4
        )

        st.download_button(
            "⬇️ Download Zone Configuration",
            data=zones_json,
            file_name="retail_zones.json",
            mime="application/json"
        )

    else:

        st.warning(
            "No zones saved. Add at least one zone "
            "before starting analysis."
        )

    st.divider()

    # ----------------------------------------------
    # PROCESSING CONFIGURATION
    # ----------------------------------------------

    st.subheader("🚀 Video Analysis")

    st.markdown(
        "### ⚙️ Processing Configuration"
    )

    confidence = st.slider(
        "Detection Confidence",
        min_value=0.10,
        max_value=0.90,
        value=0.25,
        step=0.05,
        help="Higher confidence reduces weak detections."
    )

    frame_skip = st.select_slider(
        "Frame Processing",
        options=[1, 2, 3, 5],
        value=1,
        format_func=lambda x: (
            "Every frame" if x == 1
            else f"Every {x} frames"
        ),
        help="Skipping frames can improve inference speed."
    )

    st.caption(
        f"Confidence: {confidence:.2f} | "
        f"Frame interval: {frame_skip}"
    )

    st.info(
        "Every frame provides more detailed tracking. "
        "Skipping frames can improve inference speed "
        "but may affect tracking accuracy."
    )

    # ----------------------------------------------
    # START ANALYSIS
    # ----------------------------------------------

    if st.button(
        "▶️ Start Video Analysis",
        type="primary",
        use_container_width=True
    ):

        if not zones:

            st.error(
                "Please create at least one retail zone."
            )

        else:

            try:

                processor = get_processor()

                with st.spinner(
                    "Processing video. Please wait..."
                ):

                    records, fps = (
                        processor.extract_tracking_data(
                            temp_path,
                            confidence=confidence,
                            frame_skip=frame_skip
                        )
                    )

                    effective_fps = fps / frame_skip

                    results = analyze_tracks(
                        records,
                        zones,
                        effective_fps
                    )

                    st.session_state.analysis_results = results
                    st.session_state.tracking_records = records
                    st.session_state.video_fps = fps

                    st.session_state.analysis_settings = {
                        "confidence": confidence,
                        "frame_skip": frame_skip
                    }

                    # Old annotated video is no longer current
                    old_output = st.session_state.get(
                        "annotated_video_path"
                    )

                    if old_output and os.path.exists(old_output):
                        try:
                            os.remove(old_output)
                        except OSError:
                            pass

                    st.session_state.annotated_video_path = None

                st.success(
                    "Video analysis completed successfully!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Processing failed: {error}"
                )

    # ----------------------------------------------
    # ANALYSIS SUMMARY
    # ----------------------------------------------

    if st.session_state.analysis_results is not None:

        results = st.session_state.analysis_results

        st.divider()

        st.subheader("Analysis Completed")

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Footfall",
            results["total_footfall"]
        )

        col2.metric(
            "Total Zones",
            len(results["zones"])
        )

        st.info(
            "Open the Analytics Dashboard to view "
            "detailed charts, heatmaps and reports."
        )

        # ------------------------------------------
        # PHASE 12: ANNOTATED VIDEO OUTPUT
        # ------------------------------------------

        st.divider()

        st.subheader("🎬 Annotated Video Output")

        st.write(
            "Generate a processed video with person "
            "detection, tracking IDs and retail zone outlines."
        )

        if st.button(
            "🎥 Generate Annotated Video",
            type="primary",
            use_container_width=True
        ):

            output_path = None

            try:

                processor = get_processor()

                output_file = tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".mp4"
                )

                output_path = output_file.name
                output_file.close()

                settings = st.session_state.get(
                    "analysis_settings",
                    {}
                )

                confidence_value = settings.get(
                    "confidence",
                    0.25
                )

                with st.spinner(
                    "Generating annotated video. Please wait..."
                ):

                    video_info = (
                        processor.generate_annotated_video(
                            video_path=temp_path,
                            output_path=output_path,
                            zones=st.session_state.retail_zones,
                            confidence=confidence_value
                        )
                    )

                old_output = st.session_state.get(
                    "annotated_video_path"
                )

                if old_output and os.path.exists(old_output):
                    try:
                        os.remove(old_output)
                    except OSError:
                        pass

                st.session_state.annotated_video_path = output_path

                st.success(
                    "Annotated video generated successfully!"
                )

                st.write(
                    f"Frames processed: "
                    f"{video_info['frames_processed']}"
                )

                st.write(
                    f"Resolution: "
                    f"{video_info['width']} × "
                    f"{video_info['height']}"
                )

            except Exception as error:

                if output_path and os.path.exists(output_path):
                    try:
                        os.remove(output_path)
                    except OSError:
                        pass

                st.error(
                    f"Video generation failed: {error}"
                )

        # ------------------------------------------
        # DISPLAY AND DOWNLOAD OUTPUT
        # ------------------------------------------

        annotated_path = st.session_state.get(
            "annotated_video_path"
        )

        if annotated_path and os.path.exists(annotated_path):

            st.subheader("Preview Annotated Video")

            st.video(annotated_path)

            with open(annotated_path, "rb") as video_file:

                st.download_button(
                    label="⬇️ Download Annotated Video",
                    data=video_file.read(),
                    file_name="retail_vision_annotated.mp4",
                    mime="video/mp4",
                    use_container_width=True
                )


# ==================================================
# PAGE 4: ANALYTICS DASHBOARD
# ==================================================

def show_analytics():

    st.title("📊 Analytics Dashboard")

    results = st.session_state.analysis_results

    records = st.session_state.tracking_records

    if results is None:

        st.warning(
            "Please process a video first."
        )

        return

    zones = results.get("zones", {})

    total_footfall = results.get(
        "total_footfall",
        0
    )

    total_zones = len(zones)

    dwell_values = [
        data.get("average_dwell_seconds", 0)
        for data in zones.values()
    ]

    average_dwell = (
        sum(dwell_values) / len(dwell_values)
        if dwell_values else 0
    )

    # ----------------------------------------------
    # KPI METRICS
    # ----------------------------------------------

    st.subheader("Overall Performance")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Footfall",
        total_footfall
    )

    col2.metric(
        "Retail Zones",
        total_zones
    )

    col3.metric(
        "Average Dwell Time",
        f"{average_dwell:.2f} sec"
    )

    # ----------------------------------------------
    # ANALYSIS CONFIGURATION
    # ----------------------------------------------

    settings = st.session_state.get(
        "analysis_settings",
        {}
    )

    if settings:

        st.subheader("⚙️ Analysis Configuration")

        col1, col2 = st.columns(2)

        col1.metric(
            "Detection Confidence",
            f"{settings['confidence']:.2f}"
        )

        col2.metric(
            "Frame Processing",
            f"Every {settings['frame_skip']} frame(s)"
        )

    st.divider()

    # ----------------------------------------------
    # ZONE PERFORMANCE TABLE
    # ----------------------------------------------

    st.subheader("Zone-wise Performance")

    zone_rows = []

    for name, data in zones.items():

        zone_rows.append({
            "Zone": name,
            "Unique Visitors": data.get(
                "unique_visitors",
                0
            ),
            "Average Dwell (sec)": data.get(
                "average_dwell_seconds",
                0
            ),
            "Total Dwell (sec)": data.get(
                "total_dwell_seconds",
                0
            )
        })

    zone_df = pd.DataFrame(zone_rows)

    if not zone_df.empty:

        st.dataframe(
            zone_df,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ----------------------------------------------
    # ZONE TRAFFIC CHART
    # ----------------------------------------------

    st.subheader("📍 Zone Traffic Comparison")

    if not zone_df.empty:

        fig = px.bar(
            zone_df,
            x="Zone",
            y="Unique Visitors",
            color="Zone",
            title="Unique Visitors per Zone",
            text="Unique Visitors"
        )

        fig.update_layout(
            showlegend=False
        )

        apply_plotly_theme(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ----------------------------------------------
    # DWELL TIME CHART
    # ----------------------------------------------

    st.subheader("⏱️ Average Dwell Time")

    if not zone_df.empty:

        fig = px.bar(
            zone_df,
            x="Zone",
            y="Average Dwell (sec)",
            color="Zone",
            title="Average Dwell Time per Zone",
            text="Average Dwell (sec)"
        )

        fig.update_layout(
            showlegend=False
        )

        apply_plotly_theme(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # ----------------------------------------------
    # CUSTOMER ACTIVITY TIMELINE
    # ----------------------------------------------

    st.subheader("📈 Customer Activity Timeline")

    if records:

        timeline_df = pd.DataFrame(records)

        timeline_df["time_bin"] = (
            timeline_df["time"] // 10
        ) * 10

        activity_df = (
            timeline_df.groupby("time_bin")["track_id"]
            .nunique()
            .reset_index(name="Unique IDs")
        )

        fig = px.line(
            activity_df,
            x="time_bin",
            y="Unique IDs",
            markers=True,
            title="Tracked People Over Time"
        )

        fig.update_layout(
            xaxis_title="Video Time (seconds)",
            yaxis_title="Unique Tracked IDs"
        )

        apply_plotly_theme(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(
            "No tracking records available."
        )

    st.divider()

    # ----------------------------------------------
    # CUSTOMER HEATMAP
    # ----------------------------------------------

    st.subheader("🔥 Customer Movement Heatmap")

    if records:

        x_positions = []
        y_positions = []

        for record in records:

            x1, y1, x2, y2 = record["bbox"]

            x_positions.append(
                (x1 + x2) / 2
            )

            y_positions.append(y2)

        if x_positions:

            heatmap, x_edges, y_edges = np.histogram2d(
                x_positions,
                y_positions,
                bins=30
            )

            fig = go.Figure(
                data=go.Heatmap(
                    z=heatmap.T,
                    x=(x_edges[:-1] + x_edges[1:]) / 2,
                    y=(y_edges[:-1] + y_edges[1:]) / 2,
                    colorscale="Hot"
                )
            )

            fig.update_layout(
                title="Customer Movement Density",
                xaxis_title="X Position",
                yaxis_title="Y Position",
                yaxis_autorange="reversed"
            )

            apply_plotly_theme(fig)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.divider()

    # ----------------------------------------------
    # CUSTOMER TRAJECTORIES
    # ----------------------------------------------

    st.subheader("🧭 Customer Movement Trajectories")

    if records:

        track_groups = {}

        for record in records:

            track_id = record["track_id"]

            x1, y1, x2, y2 = record["bbox"]

            center_x = (x1 + x2) / 2
            bottom_y = y2

            if track_id not in track_groups:

                track_groups[track_id] = {
                    "x": [],
                    "y": [],
                    "count": 0
                }

            track_groups[track_id]["x"].append(center_x)
            track_groups[track_id]["y"].append(bottom_y)
            track_groups[track_id]["count"] += 1

        selected_tracks = sorted(
            track_groups.items(),
            key=lambda item: item[1]["count"],
            reverse=True
        )[:15]

        fig = go.Figure()

        for track_id, points in selected_tracks:

            fig.add_trace(
                go.Scatter(
                    x=points["x"],
                    y=points["y"],
                    mode="lines+markers",
                    name=f"Person {track_id}"
                )
            )

        fig.update_layout(
            title="Tracked Person Trajectories",
            xaxis_title="X Position",
            yaxis_title="Y Position",
            yaxis_autorange="reversed"
        )

        apply_plotly_theme(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(
            "No movement trajectories available."
        )

    st.divider()

    # ----------------------------------------------
    # PERFORMANCE HIGHLIGHTS
    # ----------------------------------------------

    st.subheader("🏆 Performance Highlights")

    if zones:

        busiest_zone = max(
            zones.items(),
            key=lambda item: item[1].get(
                "unique_visitors",
                0
            )
        )

        highest_dwell = max(
            zones.items(),
            key=lambda item: item[1].get(
                "average_dwell_seconds",
                0
            )
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Busiest Zone",
            busiest_zone[0],
            f"{busiest_zone[1]['unique_visitors']} visitors"
        )

        col2.metric(
            "Highest Dwell Time",
            highest_dwell[0],
            f"{highest_dwell[1]['average_dwell_seconds']} sec"
        )

    st.divider()

    # ----------------------------------------------
    # DOWNLOAD ANALYTICS JSON
    # ----------------------------------------------

    st.subheader("📥 Export Reports")

    analytics_json = json.dumps(
        results,
        indent=4
    )

    st.download_button(
        "Download Analytics JSON",
        data=analytics_json,
        file_name="retail_analytics.json",
        mime="application/json"
    )

    # ----------------------------------------------
    # DOWNLOAD PDF
    # ----------------------------------------------

    try:

        pdf_data = generate_pdf_report(results)

        st.download_button(
            "📄 Download PDF Report",
            data=pdf_data,
            file_name="retail_vision_report.pdf",
            mime="application/pdf"
        )

    except Exception as error:

        st.error(
            f"PDF generation error: {error}"
        )


# ==================================================
# PAGE 5: AI INSIGHTS
# ==================================================

def show_insights():

    st.title("💡 AI Insights")

    results = st.session_state.analysis_results

    if results is None:

        st.warning(
            "Please process a video first."
        )

        return

    insight_data = generate_insights(results)

    st.subheader("Analysis Summary")

    st.info(
        insight_data.get(
            "summary",
            "No summary available."
        )
    )

    st.divider()

    st.subheader("Business Recommendations")

    insights = insight_data.get(
        "insights",
        []
    )

    if not insights:

        st.info(
            "No additional insights available."
        )

    for insight in insights:

        with st.container(border=True):

            st.markdown(
                f"### {insight['title']}"
            )

            st.caption(
                insight.get("type", "Insight")
            )

            st.write(
                insight["message"]
            )

            st.markdown(
                "**Recommendation**"
            )

            st.write(
                insight["recommendation"]
            )

    st.divider()

    insights_json = json.dumps(
        insight_data,
        indent=4
    )

    st.download_button(
        "⬇️ Download AI Insights",
        data=insights_json,
        file_name="retail_ai_insights.json",
        mime="application/json"
    )


# ==================================================
# PAGE 6: DATA LOGS
# ==================================================

def show_logs():

    st.title("📋 Data Logs")

    records = st.session_state.tracking_records

    if not records:

        st.warning(
            "No tracking records available. "
            "Process a video first."
        )

        return

    st.write(
        "Tracking records generated during video analysis."
    )

    df = pd.DataFrame(records)

    st.subheader("Tracking Records")

    st.dataframe(
        df.head(100),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Total tracking records: {len(df)}"
    )

    st.divider()

    logs_json = json.dumps(
        records,
        indent=4
    )

    st.download_button(
        "⬇️ Download Complete Tracking Logs",
        data=logs_json,
        file_name="retail_tracking_logs.json",
        mime="application/json"
    )
