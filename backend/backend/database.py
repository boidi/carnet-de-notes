import sqlite3
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Chemin absolu vers le fichier learning_notes.db à la racine du projet (un dossier
# au-dessus de backend/), pour que le serveur utilise toujours le même fichier
# peu importe le dossier depuis lequel uvicorn est lancé
DB_PATH = Path(__file__).resolve().parent.parent / "learning_notes.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

# check_same_thread=False : nécessaire car FastAPI peut traiter les requêtes
# sur des threads différents alors que SQLite lie une connexion à un seul thread par défaut
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Fabrique de sessions : chaque requête HTTP obtient sa propre session (voir get_db() dans main.py)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Classe de base dont héritent tous les modèles ORM (models.py)
Base = declarative_base()


# Doit rester identique à crud.DEFAULT_CATEGORY_NAME (dupliqué ici car ce module
# tourne avant la création des tables et ne peut pas importer les modèles SQLAlchemy)
DEFAULT_CATEGORY_NAME = "Sans catégorie"


def _table_exists(cur: sqlite3.Cursor, table_name: str) -> bool:
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
    return cur.fetchone() is not None


def ensure_schema():
    """Migrations manuelles exécutées avant la création des tables (Base.metadata.create_all
    dans main.py), pour ajouter des colonnes à des tables déjà existantes sans perdre de données.
    Chaque étape vérifie que sa table existe déjà, pour ne rien casser sur une base neuve
    (où ces tables n'existent pas encore et seront créées par create_all)."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    if _table_exists(cur, "categories"):
        cur.execute("PRAGMA table_info(categories)")
        columns = [row[1] for row in cur.fetchall()]
        if "description" not in columns:
            cur.execute("ALTER TABLE categories ADD COLUMN description TEXT")

    if _table_exists(cur, "notes"):
        cur.execute("PRAGMA table_info(notes)")
        note_columns = [row[1] for row in cur.fetchall()]
        if "subcategory_id" not in note_columns:
            cur.execute("ALTER TABLE notes ADD COLUMN subcategory_id INTEGER")

    # Toute note doit avoir une catégorie (règle appliquée par l'API) : les notes existantes
    # sans catégorie sont basculées vers une catégorie par défaut, créée si besoin.
    if _table_exists(cur, "categories") and _table_exists(cur, "notes"):
        cur.execute("SELECT id FROM categories WHERE name = ?", (DEFAULT_CATEGORY_NAME,))
        row = cur.fetchone()
        if row:
            default_category_id = row[0]
        else:
            cur.execute(
                "INSERT INTO categories (name, description) VALUES (?, NULL)",
                (DEFAULT_CATEGORY_NAME,),
            )
            default_category_id = cur.lastrowid

        cur.execute(
            "UPDATE notes SET category_id = ? WHERE category_id IS NULL",
            (default_category_id,),
        )

    conn.commit()
    conn.close()


# Exécuté à l'import du module, donc avant la création des tables dans main.py
ensure_schema()