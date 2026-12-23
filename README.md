# 🏬 Retail Vision AI
### AI-Powered Retail Analytics & Customer Behaviour Monitoring System

An intelligent retail analytics solution that uses **Computer Vision, YOLO and OpenCV** to analyse customer activity, monitor store footfall, track zone occupancy and calculate customer dwell time.

The project aims to help retailers understand customer movement and store activity through automated video analytics and an interactive analytics dashboard.

---

##  Project Overview

Retail Vision AI is designed to transform traditional retail monitoring into a data-driven process. By analysing video footage, the system detects and tracks customer activity and generates meaningful retail insights.

It provides visual analytics that can help retailers understand customer traffic patterns, monitor specific store zones and evaluate customer engagement.

##  Key Features

- **Customer Detection:** Detects people in video footage using YOLO-based object detection.
- **Footfall Counting:** Monitors the number of customers entering the monitored area.
- **Customer Tracking:** Tracks customer movement and helps identify unique visitors.
- **Zone Monitoring:** Allows monitoring of specific areas within a retail environment.
- **Dwell Time Analysis:** Measures the time customers spend within monitored zones.
- **Retail Analytics Dashboard:** Displays important retail statistics through an interactive dashboard.
- **Video Processing:** Processes video footage for automated customer activity analysis.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| OpenCV | Video processing and computer vision |
| YOLO | Object detection |
| Ultralytics | YOLO implementation |
| Streamlit | Interactive analytics dashboard |
| NumPy | Numerical operations |
| JSON | Analytics data storage |

##  Project Analytics

The system generates useful retail performance metrics, including:

- Total Footfall
- Unique Visitors
- Zone-wise Customer Activity
- Average Dwell Time
- Total Dwell Time

##  Dashboard Preview

The project includes an interactive dashboard for visualising customer activity and retail analytics.


##  Project Structure

```text
Retail-Vision-AI/
│
├── modules/
│   └── Core project modules
│
├── dashboard.py
├── processing.py
├── main.py
│
├── requirements.txt
├── requirements-lock.txt
├── README.md
│
└── test files and video samples
```

*Note: Update this structure to match the final repository files.*

# ⚙️ Installation & Setup

# 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
```

# 2. Navigate to the project directory

```bash
cd Retail-Vision-AI
```

# 3. Create a virtual environment

```bash
python -m venv venv
```

# 4. Activate the environment

**Windows:**
```bash
venv\Scripts\activate
```

# 5. Install dependencies

```bash
pip install -r requirements.txt
```

# Running the Project

Launch the application using the appropriate project entry point.

For the Streamlit dashboard:

```bash
streamlit run dashboard.py
```

*Ensure that the dashboard and processing modules are in their expected locations.*

# Project Objectives

1. Automate customer detection and retail footfall monitoring.
2. Analyse customer movement within specific store zones.
3. Generate useful customer dwell-time statistics.
4. Provide visual insights through an analytics dashboard.
5. Demonstrate the practical application of AI and Computer Vision in retail environments.

# Future Scope

- Real-time CCTV integration.
- Advanced customer behaviour analysis.
- Heatmap generation for customer movement.
- Improved analytics and reporting.
- Integration with retail management systems.

##  Author

Saloni Singh



⭐ If you find this project interesting, consider giving the repository a star!

**Retail Vision AI — Making Retail Smarter with Computer Vision.**
