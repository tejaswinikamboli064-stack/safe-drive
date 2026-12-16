"""Safe Drive - Python vehicle trip logging prototype.

This desktop prototype records manually entered trip locations and distance.
It does not access GPS, track in the background, provide navigation, or control
a vehicle. Use the interface only when safely parked.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
import tkinter.messagebox as messagebox

import customtkinter as ctk

APP_TITLE = "Safe Drive | Vehicle Trip Logger"
DB_PATH = Path(__file__).resolve().parent.parent / "safe_drive.db"

COLORS = {
    "background": "#0B1220",
    "sidebar": "#101A2B",
    "panel": "#152238",
    "panel_alt": "#1B2B43",
    "text": "#F4F7FB",
    "muted": "#91A2B8",
    "teal": "#36D6C4",
    "green": "#8CE0A1",
    "red": "#FF6B78",
    "border": "#263852",
}


class TripDatabase:
    """Small SQLite data layer for local trip records."""

    def __init__(self, db_path: Path = DB_PATH):
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS trips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time TEXT NOT NULL,
                end_time TEXT,
                start_location TEXT DEFAULT '',
                end_location TEXT DEFAULT '',
                distance_km REAL DEFAULT 0,
                duration_minutes INTEGER DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'Recording'
            )
        """)
        self.connection.commit()

    def get_active_trip(self):
        return self.connection.execute(
            "SELECT * FROM trips WHERE status='Recording' ORDER BY id DESC LIMIT 1"
        ).fetchone()

    def start_trip(self, start_location: str = "") -> int:
        cursor = self.connection.execute(
            """INSERT INTO trips(start_time, start_location, status)
               VALUES (?, ?, 'Recording')""",
            (datetime.now().isoformat(timespec="seconds"), start_location.strip()),
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def complete_trip(self, trip_id: int, end_location: str, distance_km: float):
        trip = self.connection.execute(
            "SELECT start_time FROM trips WHERE id=?", (trip_id,)
        ).fetchone()
        if trip is None:
            raise ValueError("Trip record was not found.")

        start = datetime.fromisoformat(trip["start_time"])
        end = datetime.now()
        duration = max(0, int((end - start).total_seconds() // 60))
        self.connection.execute(
            """UPDATE trips
               SET end_time=?, end_location=?, distance_km=?,
                   duration_minutes=?, status='Completed'
               WHERE id=?""",
            (
                end.isoformat(timespec="seconds"),
                end_location.strip(),
                distance_km,
                duration,
                trip_id,
            ),
        )
        self.connection.commit()

    def get_trips(self):
        return self.connection.execute(
            "SELECT * FROM trips ORDER BY id DESC"
        ).fetchall()

    def get_stats(self):
        return self.connection.execute("""
            SELECT COUNT(*) AS trip_count,
                   COALESCE(SUM(distance_km), 0) AS total_distance,
                   COALESCE(SUM(duration_minutes), 0) AS total_minutes
            FROM trips WHERE status='Completed'
        """).fetchone()

    def delete_all(self):
        self.connection.execute("DELETE FROM trips")
        self.connection.commit()

    def close(self):
        self.connection.close()


class SafeDriveApp(ctk.CTk):
    """Main application window and page navigation."""

    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1180x760")
        self.minsize(1000, 660)
        self.configure(fg_color=COLORS["background"])

        self.database = TripDatabase()
        self.active_trip = self.database.get_active_trip()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()

        self.main = ctk.CTkFrame(self, fg_color=COLORS["background"], corner_radius=0)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_columnconfigure(0, weight=1)
        self.navigate("Dashboard")

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self, width=230, corner_radius=0, fg_color=COLORS["sidebar"]
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(28, 34))
        ctk.CTkLabel(
            brand, text="◈", text_color=COLORS["teal"],
            font=ctk.CTkFont(size=30, weight="bold")
        ).pack(anchor="w")
        ctk.CTkLabel(
            brand, text="SAFE DRIVE", text_color=COLORS["text"],
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(
            brand, text="YOUR JOURNEY, ORGANIZED", text_color=COLORS["muted"],
            font=ctk.CTkFont(size=9, weight="bold")
        ).pack(anchor="w", pady=(3, 0))

        self.nav_buttons = {}
        for page, symbol in [
            ("Dashboard", "⌂"),
            ("Trip History", "◷"),
            ("Analytics", "▥"),
            ("Settings", "⚙"),
        ]:
            button = ctk.CTkButton(
                sidebar, text=f"   {symbol}   {page}", anchor="w", height=46,
                corner_radius=10, fg_color="transparent",
                hover_color=COLORS["panel_alt"], text_color=COLORS["text"],
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda selected=page: self.navigate(selected),
            )
            button.pack(fill="x", padx=14, pady=4)
            self.nav_buttons[page] = button

        ctk.CTkFrame(sidebar, fg_color="transparent").pack(fill="both", expand=True)
        ctk.CTkFrame(sidebar, height=1, fg_color=COLORS["border"]).pack(
            fill="x", padx=18, pady=12
        )
        ctk.CTkLabel(
            sidebar, text="●  LOCAL STORAGE ACTIVE", text_color=COLORS["green"],
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=22, pady=(4, 6))
        ctk.CTkLabel(
            sidebar, text="Safe Drive • Python PBL\nVersion 1.0.0",
            text_color=COLORS["muted"], justify="left",
            font=ctk.CTkFont(size=10)
        ).pack(anchor="w", padx=22, pady=(0, 22))

    def navigate(self, page: str):
        for name, button in self.nav_buttons.items():
            selected = name == page
            button.configure(
                fg_color=COLORS["panel_alt"] if selected else "transparent",
                text_color=COLORS["teal"] if selected else COLORS["text"],
            )
        for child in self.main.winfo_children():
            child.destroy()

        pages = {
            "Dashboard": self.show_dashboard,
            "Trip History": self.show_history,
            "Analytics": self.show_analytics,
            "Settings": self.show_settings,
        }
        pages[page]()

    def _header(self, title: str, subtitle: str):
        top = ctk.CTkFrame(self.main, fg_color="transparent")
        top.pack(fill="x", padx=34, pady=(28, 22))
        ctk.CTkLabel(
            top, text=title, text_color=COLORS["text"],
            font=ctk.CTkFont(size=27, weight="bold")
        ).pack(anchor="w")
        ctk.CTkLabel(
            top, text=subtitle, text_color=COLORS["muted"],
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", pady=(5, 0))

    def _stat_card(self, parent, title, value, note, accent=None):
        accent = accent or COLORS["teal"]
        card = ctk.CTkFrame(
            parent, fg_color=COLORS["panel"], corner_radius=16,
            border_width=1, border_color=COLORS["border"]
        )
        ctk.CTkLabel(
            card, text=title.upper(), text_color=COLORS["muted"],
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=18, pady=(17, 7))
        ctk.CTkLabel(
            card, text=value, text_color=COLORS["text"],
            font=ctk.CTkFont(size=25, weight="bold")
        ).pack(anchor="w", padx=18)
        ctk.CTkLabel(
            card, text=note, text_color=accent, font=ctk.CTkFont(size=10)
        ).pack(anchor="w", padx=18, pady=(5, 16))
        return card

    def show_dashboard(self):
        self._header("Good to see you.", "A clearer view of every journey starts here.")
        stats = self.database.get_stats()
        cards = ctk.CTkFrame(self.main, fg_color="transparent")
        cards.pack(fill="x", padx=34)
        for column in range(3):
            cards.grid_columnconfigure(column, weight=1)

        values = [
            ("Completed trips", str(stats["trip_count"]), "Journeys saved", COLORS["teal"]),
            ("Total distance", f'{stats["total_distance"]:.1f} km',
             "Recorded distance", COLORS["green"]),
            ("Time on the road",
             f'{stats["total_minutes"] // 60}h {stats["total_minutes"] % 60:02d}m',
             "Total trip duration", "#B8A5FF"),
        ]
        for index, value in enumerate(values):
            self._stat_card(cards, *value).grid(
                row=0, column=index, sticky="ew",
                padx=(0 if index == 0 else 9, 0), pady=4
            )

        control = ctk.CTkFrame(
            self.main, fg_color=COLORS["panel"], corner_radius=18,
            border_width=1, border_color=COLORS["border"]
        )
        control.pack(fill="x", padx=34, pady=(24, 18))
        top = ctk.CTkFrame(control, fg_color="transparent")
        top.pack(fill="x", padx=22, pady=(20, 6))
        ctk.CTkLabel(
            top, text="TRIP CONTROL", text_color=COLORS["muted"],
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(side="left")
        is_recording = self.active_trip is not None
        ctk.CTkLabel(
            top, text="●  RECORDING" if is_recording else "●  READY TO GO",
            text_color=COLORS["green"] if is_recording else COLORS["teal"],
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(side="right")
        ctk.CTkLabel(
            control, text="Your next journey, made simple.",
            text_color=COLORS["text"], font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", padx=22, pady=(8, 4))
        ctk.CTkLabel(
            control,
            text="Start a trip when parked and ready. Your trip details stay on this device.",
            text_color=COLORS["muted"], font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=22, pady=(0, 15))

        if is_recording:
            started = datetime.fromisoformat(self.active_trip["start_time"])
            ctk.CTkLabel(
                control,
                text=f"Started: {started:%d %b %Y • %I:%M %p}  |  "
                     f"From: {self.active_trip['start_location'] or 'Not specified'}",
                text_color=COLORS["teal"], font=ctk.CTkFont(size=11)
            ).pack(anchor="w", padx=22, pady=(0, 14))
            ctk.CTkButton(
                control, text="■   STOP & SAVE TRIP", height=44,
                fg_color=COLORS["red"], hover_color="#DB5362",
                text_color="#101522", font=ctk.CTkFont(size=12, weight="bold"),
                command=self._stop_trip_dialog
            ).pack(anchor="w", padx=22, pady=(0, 22))
        else:
            self.start_location = ctk.CTkEntry(
                control, placeholder_text="Starting location (optional)",
                height=40, width=330, fg_color=COLORS["background"],
                border_color=COLORS["border"]
            )
            self.start_location.pack(anchor="w", padx=22, pady=(0, 14))
            ctk.CTkButton(
                control, text="▶   START NEW TRIP", height=44, width=210,
                fg_color=COLORS["teal"], hover_color="#26B6A7",
                text_color="#07131D", font=ctk.CTkFont(size=12, weight="bold"),
                command=self._start_trip
            ).pack(anchor="w", padx=22, pady=(0, 22))

        recent = ctk.CTkFrame(self.main, fg_color="transparent")
        recent.pack(fill="both", expand=True, padx=34, pady=(0, 24))
        ctk.CTkLabel(
            recent, text="RECENT JOURNEYS", text_color=COLORS["text"],
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", pady=(4, 12))
        trips = self.database.get_trips()[:3]
        if not trips:
            self._empty_state(recent, "No journeys yet",
                              "Your completed trips will appear here.")
        else:
            for trip in trips:
                self._trip_row(recent, trip)

    def _start_trip(self):
        if not messagebox.askyesno(
            "Start trip",
            "Start recording this journey now?\n\n"
            "Please interact with the app only when safely parked.",
        ):
            return
        self.database.start_trip(self.start_location.get())
        self.active_trip = self.database.get_active_trip()
        self.navigate("Dashboard")

    def _stop_trip_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Complete trip")
        dialog.geometry("420x340")
        dialog.configure(fg_color=COLORS["background"])
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog, text="Complete your journey", text_color=COLORS["text"],
            font=ctk.CTkFont(size=21, weight="bold")
        ).pack(anchor="w", padx=24, pady=(24, 5))
        ctk.CTkLabel(
            dialog, text="Add the details you want to keep in your trip record.",
            text_color=COLORS["muted"], font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=24, pady=(0, 18))

        destination = ctk.CTkEntry(
            dialog, placeholder_text="Destination (optional)", height=42
        )
        destination.pack(fill="x", padx=24, pady=7)
        distance = ctk.CTkEntry(
            dialog, placeholder_text="Distance in km (e.g. 12.5)", height=42
        )
        distance.pack(fill="x", padx=24, pady=7)

        def finish():
            raw_distance = distance.get().strip() or "0"
            try:
                distance_km = float(raw_distance)
                if distance_km < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Invalid distance",
                    "Enter a valid non-negative distance in kilometres.",
                    parent=dialog,
                )
                return
            self.database.complete_trip(
                self.active_trip["id"], destination.get(), distance_km
            )
            self.active_trip = None
            dialog.destroy()
            self.navigate("Dashboard")

        ctk.CTkButton(
            dialog, text="SAVE COMPLETED TRIP", height=44,
            fg_color=COLORS["teal"], hover_color="#26B6A7",
            text_color="#07131D", font=ctk.CTkFont(size=12, weight="bold"),
            command=finish
        ).pack(fill="x", padx=24, pady=(18, 24))

    def _trip_row(self, parent, trip):
        row = ctk.CTkFrame(
            parent, fg_color=COLORS["panel"], corner_radius=12,
            border_width=1, border_color=COLORS["border"]
        )
        row.pack(fill="x", pady=5)
        start = datetime.fromisoformat(trip["start_time"])
        route = (
            f'{trip["start_location"] or "Start not specified"}  →  '
            f'{trip["end_location"] or "Destination not specified"}'
        )
        left = ctk.CTkFrame(row, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=16, pady=12)
        ctk.CTkLabel(
            left, text=route, text_color=COLORS["text"],
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
        ctk.CTkLabel(
            left, text=start.strftime("%d %b %Y  •  %I:%M %p"),
            text_color=COLORS["muted"], font=ctk.CTkFont(size=10)
        ).pack(anchor="w", pady=(4, 0))
        value = (
            "RECORDING" if trip["status"] == "Recording"
            else f'{trip["distance_km"]:.1f} km  •  {trip["duration_minutes"]} min'
        )
        ctk.CTkLabel(
            row, text=value,
            text_color=COLORS["green"] if trip["status"] == "Recording" else COLORS["teal"],
            font=ctk.CTkFont(size=11, weight="bold")
        ).pack(side="right", padx=16, pady=10)

    def _empty_state(self, parent, title: str, subtitle: str):
        box = ctk.CTkFrame(parent, fg_color=COLORS["panel"], corner_radius=14)
        box.pack(fill="x", pady=4)
        ctk.CTkLabel(
            box, text="◌", text_color=COLORS["teal"],
            font=ctk.CTkFont(size=28)
        ).pack(pady=(18, 2))
        ctk.CTkLabel(
            box, text=title, text_color=COLORS["text"],
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack()
        ctk.CTkLabel(
            box, text=subtitle, text_color=COLORS["muted"],
            font=ctk.CTkFont(size=11)
        ).pack(pady=(4, 18))

    def show_history(self):
        self._header("Trip history", "Every saved journey, in one organized place.")
        content = ctk.CTkFrame(self.main, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=34, pady=(0, 28))
        trips = self.database.get_trips()
        ctk.CTkLabel(
            content, text=f"{len(trips)} TRIP RECORDS",
            text_color=COLORS["muted"], font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        if not trips:
            self._empty_state(content, "Your history is empty",
                              "Start and complete a trip to see it here.")
        else:
            for trip in trips:
                self._trip_row(content, trip)

    def show_analytics(self):
        self._header("Journey insights", "A simple overview of your recorded travel activity.")
        stats = self.database.get_stats()
        content = ctk.CTkFrame(self.main, fg_color="transparent")
        content.pack(fill="x", padx=34)
        for column in range(2):
            content.grid_columnconfigure(column, weight=1)

        average = (
            stats["total_distance"] / stats["trip_count"]
            if stats["trip_count"] else 0
        )
        metrics = [
            ("Total journeys", str(stats["trip_count"]), "Completed trip records", COLORS["teal"]),
            ("Distance logged", f'{stats["total_distance"]:.1f} km',
             "Sum of entered distances", COLORS["green"]),
            ("Total duration",
             f'{stats["total_minutes"] // 60}h {stats["total_minutes"] % 60:02d}m',
             "Recorded journey time", "#B8A5FF"),
            ("Average distance", f"{average:.1f} km",
             "Per completed trip", COLORS["teal"]),
        ]
        for index, metric in enumerate(metrics):
            self._stat_card(content, *metric).grid(
                row=index // 2, column=index % 2, sticky="ew",
                padx=(0 if index % 2 == 0 else 9, 0), pady=8
            )

        note = ctk.CTkFrame(self.main, fg_color=COLORS["panel"], corner_radius=14)
        note.pack(fill="x", padx=34, pady=16)
        ctk.CTkLabel(
            note, text="INSIGHT NOTE", text_color=COLORS["teal"],
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=18, pady=(16, 5))
        ctk.CTkLabel(
            note,
            text=("Analytics are calculated from trip details saved on this device. "
                  "Distance is entered by the user and is not GPS-measured."),
            text_color=COLORS["muted"], wraplength=760, justify="left",
            font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=18, pady=(0, 16))

    def show_settings(self):
        self._header(
            "Settings & privacy",
            "Understand how Safe Drive stores and handles your information."
        )
        panel = ctk.CTkFrame(
            self.main, fg_color=COLORS["panel"], corner_radius=16,
            border_width=1, border_color=COLORS["border"]
        )
        panel.pack(fill="x", padx=34, pady=4)
        details = [
            ("LOCAL DATABASE",
             "Trip records are stored in a SQLite database on this computer."),
            ("LOCATION PRIVACY",
             "This desktop prototype does not access GPS or collect location in the background. "
             "Locations are entered manually."),
            ("DISTANCE ACCURACY",
             "Distance is entered by the user. It is not measured by GPS in this version."),
            ("SAFE USE",
             "Start or stop a trip only when safely parked. Safe Drive is a trip logger, "
             "not a navigation or vehicle-control system."),
        ]
        for title, description in details:
            block = ctk.CTkFrame(panel, fg_color="transparent")
            block.pack(fill="x", padx=20, pady=13)
            ctk.CTkLabel(
                block, text=title, text_color=COLORS["teal"],
                font=ctk.CTkFont(size=10, weight="bold")
            ).pack(anchor="w")
            ctk.CTkLabel(
                block, text=description, text_color=COLORS["text"],
                wraplength=780, justify="left", font=ctk.CTkFont(size=11)
            ).pack(anchor="w", pady=(5, 0))
            ctk.CTkFrame(panel, height=1, fg_color=COLORS["border"]).pack(
                fill="x", padx=20
            )

        ctk.CTkButton(
            self.main, text="DELETE ALL TRIP RECORDS",
            fg_color="#492632", hover_color="#633141",
            text_color="#FFB5BD", height=42, command=self._clear_data
        ).pack(anchor="w", padx=34, pady=18)

    def _clear_data(self):
        if messagebox.askyesno(
            "Delete all records",
            "This permanently deletes all saved trip records. Continue?",
        ):
            self.database.delete_all()
            self.active_trip = None
            self.navigate("Settings")

    def on_close(self):
        self.database.close()
        self.destroy()


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")
    SafeDriveApp().mainloop()
