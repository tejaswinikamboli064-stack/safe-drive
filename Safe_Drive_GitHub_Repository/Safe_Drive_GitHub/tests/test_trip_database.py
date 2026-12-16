import tempfile
import unittest
from pathlib import Path
from datetime import datetime, timedelta

from src.app import TripDatabase


class TripDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_safe_drive.db"
        self.database = TripDatabase(self.db_path)

    def tearDown(self):
        self.database.close()
        self.temp_dir.cleanup()

    def test_start_trip_creates_recording_trip(self):
        trip_id = self.database.start_trip("College")
        active = self.database.get_active_trip()
        self.assertEqual(active["id"], trip_id)
        self.assertEqual(active["status"], "Recording")
        self.assertEqual(active["start_location"], "College")

    def test_complete_trip_saves_destination_and_distance(self):
        trip_id = self.database.start_trip("Home")
        self.database.complete_trip(trip_id, "College", 8.5)
        trip = self.database.get_trips()[0]
        self.assertEqual(trip["status"], "Completed")
        self.assertEqual(trip["end_location"], "College")
        self.assertAlmostEqual(trip["distance_km"], 8.5)
        self.assertIsNotNone(trip["end_time"])

    def test_stats_include_completed_trips(self):
        trip_id = self.database.start_trip("A")
        self.database.complete_trip(trip_id, "B", 12.0)
        stats = self.database.get_stats()
        self.assertEqual(stats["trip_count"], 1)
        self.assertAlmostEqual(stats["total_distance"], 12.0)

    def test_delete_all_removes_trip_records(self):
        self.database.start_trip("Test")
        self.database.delete_all()
        self.assertEqual(len(self.database.get_trips()), 0)


if __name__ == "__main__":
    unittest.main()
