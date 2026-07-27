# Schémas Pydantic : définissent la forme des données acceptées/renvoyées par l'API.
# Séparés des modèles SQLAlchemy (models.py) qui décrivent, eux, les tables en base.
from pydantic import BaseModel, ConfigDict


# Champs attendus dans le corps d'une requête POST /categories
class CategoryCreate(BaseModel):
    name: str
    description: str | None = None


# Réponse renvoyée par l'API : reprend CategoryCreate + l'id généré par la base
class CategoryResponse(CategoryCreate):
    id: int


class TagCreate(BaseModel):
    name: str


class TagResponse(TagCreate):
    id: int


# Champs attendus dans le corps d'une requête POST /subcategories
class SubcategoryCreate(BaseModel):
    name: str
    category_id: int


class SubcategoryResponse(SubcategoryCreate):
    id: int


# Champs attendus pour créer ou mettre à jour une note (POST /notes, PUT /notes/{id})
class NoteCreate(BaseModel):
    title: str
    content: str
    summary: str | None = None
    # Requis (pas de valeur par défaut) : FastAPI renvoie 422 si absent, ce qui applique
    # la règle métier "toute note doit avoir une catégorie" au niveau de l'API
    category_id: int
    subcategory_id: int | None = None
    tag_ids: list[int] | None = None


class NoteResponse(NoteCreate):
    id: int
    tag_ids: list[int] = []
    # from_attributes permet de construire la réponse directement à partir
    # d'un objet ORM (ex: Note SQLAlchemy) et pas seulement d'un dict
    model_config = ConfigDict(from_attributes=True)