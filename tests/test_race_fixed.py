import asyncio
import pytest
from pathlib import Path
import tempfile
import shutil
from src.worker_fixed import DataStoreLocked, process_batch_safe, concurrent_increments_safe


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path)


@pytest.fixture
def data_store(temp_dir):
    """Create a DataStoreLocked instance for testing."""
    return DataStoreLocked(temp_dir / "test_data.json")


@pytest.mark.asyncio
async def test_concurrent_writes_stable(data_store):
    """
    STABLE TEST: Concurrent writes with locking - no race condition.
    """
    items = ["value_a", "value_b", "value_c", "value_d", "value_e"]
    
    await process_batch_safe(data_store, items)
    
    data = await data_store.read_data()
    
    # Now this always passes
    assert len(data) == 5, f"Expected 5 items, got {len(data)}"
    
    for i, expected_value in enumerate(items):
        key = f"item_{i}"
        assert key in data, f"Missing key: {key}"
        assert data[key] == expected_value


@pytest.mark.asyncio
async def test_counter_increment_stable(data_store):
    """
    STABLE TEST: Counter increments with locking - no lost updates.
    """
    increment_count = 10
    
    await concurrent_increments_safe(data_store, "counter", increment_count)
    
    data = await data_store.read_data()
    actual_count = data.get("counter", 0)
    
    # Now this always passes - no lost updates
    assert actual_count == increment_count, \
        f"Expected counter to be {increment_count}, got {actual_count}"


@pytest.mark.asyncio
async def test_high_concurrency_stable(data_store):
    """
    STABLE TEST: Even with high concurrency, locking prevents issues.
    """
    increment_count = 50
    
    await concurrent_increments_safe(data_store, "high_counter", increment_count)
    
    data = await data_store.read_data()
    actual_count = data.get("high_counter", 0)
    
    assert actual_count == increment_count
