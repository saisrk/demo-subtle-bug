import asyncio
import pytest
from pathlib import Path
import tempfile
import shutil
from src.worker import DataStore, process_batch, concurrent_increments


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path)


@pytest.fixture
def data_store(temp_dir):
    """Create a DataStore instance for testing."""
    return DataStore(temp_dir / "test_data.json")


@pytest.mark.asyncio
async def test_concurrent_writes_flaky(data_store):
    """
    FLAKY TEST: Concurrent writes cause race condition.
    Sometimes passes, sometimes fails depending on timing.
    """
    items = ["value_a", "value_b", "value_c", "value_d", "value_e"]
    
    await process_batch(data_store, items)
    
    # Read back the data
    data = await data_store.read_data()
    
    # This assertion is flaky - sometimes items are lost due to race condition
    assert len(data) == 5, f"Expected 5 items, got {len(data)}"
    
    for i, expected_value in enumerate(items):
        key = f"item_{i}"
        assert key in data, f"Missing key: {key}"
        assert data[key] == expected_value


@pytest.mark.asyncio
async def test_counter_increment_flaky(data_store):
    """
    FLAKY TEST: Lost updates in counter increments.
    Expected: 10, but often gets less due to race condition.
    """
    increment_count = 10
    
    await concurrent_increments(data_store, "counter", increment_count)
    
    data = await data_store.read_data()
    actual_count = data.get("counter", 0)
    
    # This often fails - we expect 10 but get less due to lost updates
    assert actual_count == increment_count, \
        f"Expected counter to be {increment_count}, got {actual_count}"


@pytest.mark.asyncio
async def test_sequential_writes_stable(data_store):
    """
    STABLE TEST: Sequential writes work fine (no race condition).
    """
    for i in range(5):
        await data_store.write_data(f"item_{i}", f"value_{i}")
    
    data = await data_store.read_data()
    assert len(data) == 5
