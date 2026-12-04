import asyncio
from pathlib import Path


class LocalFileStorage:
    def __init__(self, base_dir: Path) -> None:
        self._base_dir = base_dir
        self._base_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        if Path(key).name != key:
            raise ValueError("Invalid storage key.")
        return self._base_dir / key

    async def save(self, key: str, content: bytes) -> None:
        await asyncio.to_thread(self._path(key).write_bytes, content)

    async def read(self, key: str) -> bytes:
        return await asyncio.to_thread(self._path(key).read_bytes)

    async def delete(self, key: str) -> None:
        path = self._path(key)
        if await asyncio.to_thread(path.exists):
            await asyncio.to_thread(path.unlink)
