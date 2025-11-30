import asyncio
import json
from pathlib import Path


class DataStore:
    """A simple data store with a race condition in write operations."""
    
    def __init__(self, filepath):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
    
    async def read_data(self):
        """Read data from the file."""
        if not self.filepath.exists():
            return {}
        
        with open(self.filepath, 'r') as f:
            return json.load(f)
    
    async def write_data(self, key, value):
        """Write data to the file - HAS RACE CONDITION!"""
        # Simulate some processing time
        await asyncio.sleep(0.01)
        
        # Read current data
        data = await self.read_data()
        
        # Simulate more processing
        await asyncio.sleep(0.01)
        
        # Update and write back (RACE CONDITION HERE!)
        data[key] = value
        with open(self.filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    async def increment_counter(self, key):
        """Increment a counter - demonstrates race condition clearly."""
        data = await self.read_data()
        current = data.get(key, 0)
        
        # Simulate processing delay where race can occur
        await asyncio.sleep(0.01)
        
        data[key] = current + 1
        with open(self.filepath, 'w') as f:
            json.dump(data, f, indent=2)


async def process_batch(store, items):
    """Process multiple items concurrently - triggers race condition."""
    tasks = [store.write_data(f"item_{i}", item) for i, item in enumerate(items)]
    await asyncio.gather(*tasks)


async def concurrent_increments(store, key, count):
    """Run multiple increments concurrently - shows lost updates."""
    tasks = [store.increment_counter(key) for _ in range(count)]
    await asyncio.gather(*tasks)
