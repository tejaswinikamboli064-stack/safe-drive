# System Architecture

Safe Drive uses a simple layered architecture.

```text
+-------------------------------+
|       Presentation Layer      |
| Dashboard | History | Analytics|
|          | Settings            |
+---------------+---------------+
                |
                v
+-------------------------------+
|       Application Layer       |
| Trip start/stop control       |
| Duration calculation          |
| Input validation              |
+---------------+---------------+
                |
                v
+-------------------------------+
|           Data Layer          |
| SQLite trip records           |
| Insert | Update | Retrieve    |
+-------------------------------+
```

## Modules

1. **User Interface:** Displays screens and receives user actions.
2. **Trip Controller:** Creates and completes a trip session.
3. **Trip Processor:** Calculates duration and validates entered distance.
4. **Trip History Storage:** Saves and retrieves records using SQLite.
5. **Analytics:** Summarizes completed trip count, distance and duration.

## Data fields

Each trip stores an identifier, start timestamp, end timestamp, start location,
end location, manually entered distance, calculated duration and status.

## Scope note

The report discusses permission-based location services as an optional capability.
The current desktop implementation does not include a location collector or GPS API.
