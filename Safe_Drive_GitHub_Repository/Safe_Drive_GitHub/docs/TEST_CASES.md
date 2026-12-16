# Test Cases

Run automated database tests with:

```bash
python -m unittest discover -s tests -v
```

| ID | Test | Expected result |
|---|---|---|
| TC-01 | Create a new trip | A trip record is created with Recording status |
| TC-02 | Retrieve active trip | The current Recording trip is returned |
| TC-03 | Complete a trip | End time, destination, distance and duration are saved |
| TC-04 | Retrieve trip history | Saved trips are returned in newest-first order |
| TC-05 | Calculate dashboard statistics | Completed trip count, distance and minutes are summarized |
| TC-06 | Delete all records | The trip table becomes empty |

Manual UI checks should also confirm that invalid negative or non-numeric distance
is rejected and that confirmation dialogs behave as expected.

Do not claim manual tests passed until they have actually been performed on the target
computer. Record observed results during the project demonstration.
