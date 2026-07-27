# Point d'entrée de l'API : déclare les routes HTTP et les branche sur la couche crud.py.
# Lancement : uvicorn main:app --reload (depuis le dossier backend/)
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from crud import (
    NoteValidationError,
    create_category,
    create_note,
    create_subcategory,
    create_tag,
    delete_category,
    delete_note,
    delete_subcategory,
    delete_tag,
    get_categories,
    get_notes,
    get_subcategories,
    get_tags,
    update_note,
)
from database import Base, SessionLocal, engine
from schemas import (
    CategoryCreate,
    CategoryResponse,
    NoteCreate,
    NoteResponse,
    SubcategoryCreate,
    SubcategoryResponse,
    TagCreate,
    TagResponse,
)

# Crée les tables SQLite (categories, tags, notes, note_tags) si elles n'existent pas encore
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Learning Notes API",
    description="API simple pour gérer des notes, catégories et tags",
)

# Autorise le frontend Angular (servi sur le port 4200 en dev) à appeler cette API
# depuis le navigateur, malgré le port différent (8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    """Ouvre une session de base de données pour la durée d'une requête,
    puis la referme automatiquement (pattern de dépendance FastAPI)."""
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@app.get("/categories", response_model=list[CategoryResponse])
def read_categories(db: Session = Depends(get_db)):
    return get_categories(db)


@app.post("/categories", response_model=CategoryResponse)
def add_category(category: CategoryCreate, db: Session = Depends(get_db)):
    return create_category(db, category)


@app.delete("/categories/{category_id}", response_model=CategoryResponse)
def remove_category(category_id: int, db: Session = Depends(get_db)):
    category = delete_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@app.get("/subcategories", response_model=list[SubcategoryResponse])
def read_subcategories(category_id: int | None = None, db: Session = Depends(get_db)):
    return get_subcategories(db, category_id)


@app.post("/subcategories", response_model=SubcategoryResponse)
def add_subcategory(subcategory: SubcategoryCreate, db: Session = Depends(get_db)):
    created = create_subcategory(db, subcategory)
    if not created:
        raise HTTPException(status_code=404, detail="Category not found")
    return created


@app.delete("/subcategories/{subcategory_id}", response_model=SubcategoryResponse)
def remove_subcategory(subcategory_id: int, db: Session = Depends(get_db)):
    subcategory = delete_subcategory(db, subcategory_id)
    if not subcategory:
        raise HTTPException(status_code=404, detail="Subcategory not found")
    return subcategory


@app.get("/tags", response_model=list[TagResponse])
def read_tags(db: Session = Depends(get_db)):
    return get_tags(db)


@app.post("/tags", response_model=TagResponse)
def add_tag(tag: TagCreate, db: Session = Depends(get_db)):
    return create_tag(db, tag)


@app.delete("/tags/{tag_id}", response_model=TagResponse)
def remove_tag(tag_id: int, db: Session = Depends(get_db)):
    tag = delete_tag(db, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return tag


@app.get("/notes", response_model=list[NoteResponse])
def read_notes(db: Session = Depends(get_db)):
    return get_notes(db)


# C'est cet endpoint que le formulaire Angular appelle pour enregistrer une nouvelle saisie en base
@app.post("/notes", response_model=NoteResponse)
def add_note(note: NoteCreate, db: Session = Depends(get_db)):
    try:
        return create_note(db, note)
    except NoteValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/notes/{note_id}", response_model=NoteResponse)
def edit_note(note_id: int, note: NoteCreate, db: Session = Depends(get_db)):
    try:
        updated = update_note(db, note_id, note)
    except NoteValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not updated:
        raise HTTPException(status_code=404, detail="Note not found")
    return updated


@app.delete("/notes/{note_id}", response_model=NoteResponse)
def remove_note(note_id: int, db: Session = Depends(get_db)):
    note = delete_note(db, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note