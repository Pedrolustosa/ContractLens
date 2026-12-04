import asyncio
from pathlib import Path


class LocalFileStorage:
    """Storage em disco. Um adapter S3 pode implementar o mesmo port `FileStorage`."""

    def __init__(self, base_dir: Path) -> None:
        self._base_dir = base_dir
        self._base_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        if Path(key).name != key:
            raise ValueError("Chave de storage inválida.")
        return self._base_dir / key

    async def save(self, key: str, content: bytes) -> None:
        await asyncio.to_thread(self._path(key).write_bytes, content)

    async def read(self, key: str) -> bytes:
        return await asyncio.to_thread(self._path(key).read_bytes)
