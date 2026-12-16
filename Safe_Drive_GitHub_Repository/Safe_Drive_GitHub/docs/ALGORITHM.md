# Algorithm

1. Launch the application and display the dashboard.
2. Read the locally stored trip records from SQLite.
3. When the user selects **Start Trip**, check that no trip is already active.
4. Create a trip record and capture the start timestamp.
5. Keep the trip in the `Recording` state.
6. When the user selects **Stop & Save Trip**, request destination and distance.
7. Validate that the distance is a non-negative number.
8. Capture the end timestamp.
9. Calculate duration by subtracting the start timestamp from the end timestamp.
10. Update the trip record with end details and set status to `Completed`.
11. Display the updated dashboard and trip history.

## Trip states

- **Not Started:** No active trip exists.
- **Recording:** A trip has been started and not yet completed.
- **Completed:** End details and calculated duration have been saved.
