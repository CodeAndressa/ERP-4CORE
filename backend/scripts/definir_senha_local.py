"""Troca a senha de um usuário no banco LOCAL (SQLite backend/app.db).

Uso, de dentro de backend/:
    .venv\\Scripts\\python.exe scripts\\definir_senha_local.py andressa@4core.site

A senha é digitada no terminal (não aparece na tela) e nunca passa por
argumento. Só mexe no SQLite local: recusa qualquer outro banco.
"""

import getpass
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.security import get_password_hash  # noqa: E402

DB = Path(__file__).resolve().parents[1] / "app.db"


def main() -> None:
    if len(sys.argv) != 2:
        print("Uso: python scripts/definir_senha_local.py <email>")
        sys.exit(1)
    email = sys.argv[1].strip().lower()
    if not DB.exists():
        print(f"Banco local não encontrado em {DB}")
        sys.exit(1)
    conn = sqlite3.connect(DB)
    if not conn.execute("select 1 from users where lower(email) = ?", (email,)).fetchone():
        print(f"Usuário {email} não existe no banco local.")
        sys.exit(1)
    senha = getpass.getpass("Nova senha local: ")
    if len(senha) < 8 or senha != getpass.getpass("Repita a senha: "):
        print("Senhas diferentes ou com menos de 8 caracteres. Nada foi alterado.")
        sys.exit(1)
    conn.execute("update users set hashed_password = ?, is_active = 1 where lower(email) = ?", (get_password_hash(senha), email))
    conn.commit()
    print(f"Senha local de {email} atualizada. Produção não foi alterada.")


if __name__ == "__main__":
    main()
