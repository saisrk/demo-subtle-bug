import asyncio
import json
from pathlib import Path


class DataStoreLocked:
    """A data store with proper locking to prevent race conditions."""
    
    def __init__(self, filepath):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self._lock = asyncio.Lock()  # FIX: Add lock for synchronization
    
    async def read_data(self):
        """Read data from the file."""
        if not self.filepath.exists():
            return {}
        
        with open(self.filepath, 'r') as f:
            return json.load(f)
    
    async def write_data(self, key, value):
        """Write data to the file - NOW THREAD-SAFE!"""
        async with self._lock:  # FIX: Acquire lock before read-modify-write
            await asyncio.sleep(0.01)
            
            data = await self.read_data()
            
            await asyncio.sleep(0.01)
            
            data[key] = value
            with open(self.filepath, 'w') as f:
                json.dump(data, f, indent=2)
    
    async def increment_counter(self, key):
        """Increment a counter - now atomic with lock."""
        async with self._lock:  # FIX: Protect the entire read-modify-write cycle
            data = await self.read_data()
            current = data.get(key, 0)
            
            await asyncio.sleep(0.01)
            
            data[key] = current + 1
            with open(self.filepath, 'w') as f:
                json.dump(data, f, indent=2)


async def process_batch_safe(store, items):
    """Process multiple items concurrently - now safe with locking."""
    tasks = [store.write_data(f"item_{i}", item) for i, item in enumerate(items)]
    await asyncio.gather(*tasks)


async def concurrent_increments_safe(store, key, count):
    """Run multiple increments concurrently - now safe with locking."""
    tasks = [store.increment_counter(key) for _ in range(count)]
    await asyncio.gather(*tasks)
