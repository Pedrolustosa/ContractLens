"""Exporta o OpenAPI da API para gerar os tipos do front (`make gen-api`).

Uso: uv run python scripts/export_openapi.py ../ContractLensClient/openapi/openapi.json
"""

import json
import sys
from pathlib import Path

from app.config import Settings
from app.main import create_app


def main() -> None:
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "openapi.json")
    app = create_app(
        Settings(database_url="sqlite+aiosqlite://", storage_dir=Path("/tmp/contractlens-openapi"))
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"OpenAPI exportado em {target}")


if __name__ == "__main__":
    main()
