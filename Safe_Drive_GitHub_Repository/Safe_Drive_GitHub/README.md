# Safe Drive — Smart Vehicle Trip Logger

A Python desktop prototype for recording and reviewing personal vehicle journeys.
This project is based on the supplied Project-Based Learning (PBL) report.

## Project information

- **Project:** Safe Drive
- **PBL domain:** Python Programming
- **Department:** CSE-CS (Cyber Security)
- **Institution:** Narsimha Reddy Engineering College
- **Academic year:** 2026–2027
- **Faculty mentor:** Mr. Praveen

### Team

| Roll number | Student name |
|---|---|
| 25X05A6206 | K. Tejaswini |
| 25X05A6207 | N. Vamshi Krishna |
| 25X05A6201 | A. Vinay Kumar |
| 24X01A6239 | E. Spandana |

## Problem statement

Trip details such as date, route, distance and duration are often not maintained
in one consistent place. Manual notes may be incomplete or difficult to review.
Safe Drive provides a simple local application for creating, saving and reviewing
trip records.

## Objectives

1. Provide controls to start and stop a trip.
2. Record date, start time, end time and duration.
3. Store start location, destination and distance when supplied by the user.
4. Maintain trip history for later review.
5. Present a simple dashboard and journey summaries.
6. Respect location privacy and avoid collecting unnecessary data.

## Features in this Python prototype

- Dashboard with completed-trip count, distance and duration.
- Start and stop trip workflow.
- Optional manual start and destination entry.
- Duration calculated from start and end timestamps.
- Distance entered manually in kilometres.
- Persistent trip history using SQLite.
- Basic analytics summary.
- Privacy and safe-use information.
- Option to delete all local trip records.

## Technology stack

- Python 3.9+
- CustomTkinter — desktop user interface
- SQLite — local trip record storage
- Tkinter message boxes — confirmations and validation feedback

## Project structure

```text
Safe_Drive/
├── src/
│   └── app.py
├── tests/
│   └── test_trip_database.py
├── docs/
│   ├── ARCHITECTURE.md
│   ├── ALGORITHM.md
│   └── TEST_CASES.md
├── assets/
│   └── screenshots/
│       └── .gitkeep
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Installation

1. Install Python 3.9 or newer.
2. Clone this repository:

   ```bash
   git clone https://github.com/YOUR-USERNAME/safe-drive.git
   cd safe-drive
   ```

3. (Recommended) Create and activate a virtual environment:

   **Windows**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

## Run the application

From the repository root:

```bash
python src/app.py
```

The SQLite database `safe_drive.db` is created automatically in the repository
root when the application starts.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## System workflow

1. Launch Safe Drive.
2. Enter an optional starting location.
3. Start a trip while safely parked.
4. At the end of the journey, stop the trip while safely parked.
5. Enter an optional destination and the trip distance.
6. Review the saved summary in Trip History or Analytics.

## Current implementation scope and limitations

The supplied PBL report discusses GPS/location services and route information as
possible capabilities when permission and device support are available. This
repository currently implements a **desktop prototype**:

- It does not collect live GPS coordinates.
- It does not automatically measure distance.
- It does not display live maps or route polylines.
- Start and destination are manually entered.
- Distance is manually entered by the user.
- It does not provide emergency calling, vehicle control or guaranteed road safety.

These limitations are stated clearly so that the repository does not claim
features that have not been implemented. GPS, map display, export/backup and
additional security controls are possible future enhancements.

## Privacy and safe use

Trip records are stored locally in SQLite. Do not upload your personal
`safe_drive.db` file to a public repository. Do not use or interact with the
application while driving. Safe Drive is a trip-recording aid, not a navigation
service or a replacement for safe driving practices.

## Future scope

- Optional permission-based GPS collection on a supported platform.
- Route visualization when valid location samples are available.
- Weekly and monthly trip reports.
- Export and backup of selected trip records.
- App-level authentication and appropriate protection of stored data.
- Optional emergency contact and vehicle-maintenance reminder features.

## References

- GPS.gov — GPS Overview: https://www.gps.gov/systems/gps/
- GPS.gov — GPS Accuracy: https://www.gps.gov/systems/gps/performance/accuracy/
- Android Developers — Location permissions: https://developer.android.com/develop/sensors-and-location/location/permissions
- Android Developers — Location services: https://developer.android.com/develop/sensors-and-location/location
- Google Maps Platform Documentation: https://developers.google.com/maps/documentation
- OWASP — Mobile Application Security Verification Standard: https://mas.owasp.org/MASVS/
- Ian Sommerville, *Software Engineering*, 10th Edition, Pearson, 2015.

## Repository note

Replace `YOUR-USERNAME` in the clone command with the GitHub username or
organization that owns the repository. Add genuine application screenshots
after running and testing the application.
