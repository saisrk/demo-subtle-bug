# Race Condition Demo

This project demonstrates a classic race condition in asynchronous code and how to fix it.

## The Problem

`src/worker.py` contains a `DataStore` class with a race condition:
- Multiple async operations read, modify, and write to the same file
- Without synchronization, concurrent writes can overwrite each other
- Results in lost updates and flaky tests

## The Race Condition

The bug occurs in the read-modify-write cycle:
1. Task A reads the file (counter = 5)
2. Task B reads the file (counter = 5)
3. Task A increments and writes (counter = 6)
4. Task B increments and writes (counter = 6) ← Lost update! Should be 7

## Symptoms

- **Flaky tests**: `test_counter_increment_flaky` sometimes passes, sometimes fails
- **Lost data**: Concurrent writes overwrite each other
- **Intermittent CI failures**: See `ci_failure.log` for example

## The Fix

`src/worker_fixed.py` solves the race condition using `asyncio.Lock`:
- Protects the entire read-modify-write cycle
- Ensures only one coroutine can modify the file at a time
- Makes operations atomic from the application's perspective

## Running Tests

```bash
# Install dependencies
pip install -r requirements.txt

# Run flaky tests (may fail intermittently)
pytest tests/test_race.py -v

# Run fixed tests (always pass)
pytest tests/test_race_fixed.py -v
```

## Key Takeaway

Always protect shared resources in concurrent code with proper synchronization mechanisms:
- `asyncio.Lock` for async Python code
- `threading.Lock` for threaded Python code
- File locks for cross-process synchronization
- Atomic operations where possible
