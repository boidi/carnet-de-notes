# Couche d'accès aux données : toutes les opérations de lecture/écriture en base
# passent par ces fonctions, appelées depuis les endpoints définis dans main.py.
from sqlalchemy.orm import Session

from models import Category, Note, Subcategory, Tag
from schemas import CategoryCreate, NoteCreate, NoteResponse, SubcategoryCreate, TagCreate

# Catégorie de repli utilisée quand une note doit obligatoirement avoir une catégorie
# mais que l'utilisateur n'en a jamais choisi (ancienne donnée) ou vient d'en supprimer une
DEFAULT_CATEGORY_NAME = "Sans catégorie"


class NoteValidationError(Exception):
    """Levée quand category_id/subcategory_id d'une note sont invalides ou incohérents
    entre eux (ex: sous-catégorie n'appartenant pas à la catégorie choisie)."""


def _get_or_create_default_category(db: Session) -> Category:
    category = db.query(Category).filter(Category.name == DEFAULT_CATEGORY_NAME).first()
    if not category:
        category = Category(name=DEFAULT_CATEGORY_NAME, description=None)
        db.add(category)
        db.commit()
        db.refresh(category)
    return category


def _validate_note_category_fields(db: Session, note: NoteCreate) -> None:
    category = db.query(Category).filter(Category.id == note.category_id).first()
    if not category:
        raise NoteValidationError("Category not found")

    if note.subcategory_id is not None:
        subcategory = db.query(Subcategory).filter(Subcategory.id == note.subcategory_id).first()
        if not subcategory:
            raise NoteValidationError("Subcategory not found")
        if subcategory.category_id != note.category_id:
            raise NoteValidationError("Subcategory does not belong to the selected category")


def _note_to_response(note: Note) -> NoteResponse:
    """Convertit un objet ORM Note en schéma NoteResponse,
    en remplaçant la liste d'objets Tag par la liste de leurs id (tag_ids)."""
    return NoteResponse(
        id=note.id,
        title=note.title,
        content=note.content,
        summary=note.summary,
        category_id=note.category_id,
        subcategory_id=note.subcategory_id,
        tag_ids=[tag.id for tag in note.tags],
    )


def create_category(db: Session, category: CategoryCreate):
    db_category = Category(name=category.name, description=category.description)
    db.add(db_category)
    db.commit()
    db.refresh(db_category)  # récupère l'id généré par SQLite après l'insertion
    return db_category


def get_categories(db: Session):
    return db.query(Category).all()


def delete_category(db: Session, category_id: int):
    category = db.query(Category).filter(Category.id == category_id).first()
    if category:
        # Une note doit toujours avoir une catégorie : on réassigne ses notes à la catégorie
        # par défaut plutôt que de les laisser sans catégorie. On évite de se réassigner
        # soi-même si c'est justement "Sans catégorie" qu'on supprime.
        #
        # Ces réassignations sont faites via des UPDATE en base (bulk update), committés
        # AVANT le db.delete(category) qui suit : si on modifiait plutôt les attributs des
        # objets ORM Note en mémoire, SQLAlchemy, lors du flush de la suppression de la
        # catégorie, retraite la relation Category.notes et écrase ce changement en remettant
        # category_id à NULL (comportement par défaut pour une relation one-to-many sans
        # cascade explicite). Committer la réassignation avant garantit qu'il ne reste plus
        # aucune note à "nettoyer" au moment de la suppression.
        if category.name != DEFAULT_CATEGORY_NAME:
            default_category = _get_or_create_default_category(db)
            db.query(Note).filter(Note.category_id == category_id).update(
                {"category_id": default_category.id, "subcategory_id": None},
                synchronize_session=False,
            )
            db.commit()

        # Les sous-catégories sont supprimées en cascade (cascade="all, delete-orphan" sur
        # Category.subcategories), mais ce cascade ORM ne passe pas par delete_subcategory()
        # et ne nettoie donc pas les notes qui les référencent : on le fait explicitement ici,
        # avant la suppression, pour la même raison que ci-dessus.
        subcategory_ids = [sub.id for sub in category.subcategories]
        if subcategory_ids:
            db.query(Note).filter(Note.subcategory_id.in_(subcategory_ids)).update(
                {"subcategory_id": None}, synchronize_session=False
            )
            db.commit()

        db.delete(category)
        db.commit()
    return category


def create_subcategory(db: Session, subcategory: SubcategoryCreate):
    category = db.query(Category).filter(Category.id == subcategory.category_id).first()
    if not category:
        return None
    db_subcategory = Subcategory(name=subcategory.name, category_id=subcategory.category_id)
    db.add(db_subcategory)
    db.commit()
    db.refresh(db_subcategory)
    return db_subcategory


def get_subcategories(db: Session, category_id: int | None = None):
    query = db.query(Subcategory)
    if category_id is not None:
        query = query.filter(Subcategory.category_id == category_id)
    return query.all()


def delete_subcategory(db: Session, subcategory_id: int):
    subcategory = db.query(Subcategory).filter(Subcategory.id == subcategory_id).first()
    if subcategory:
        # La sous-catégorie est facultative sur une note : on détache plutôt que de bloquer
        for note in db.query(Note).filter(Note.subcategory_id == subcategory_id).all():
            note.subcategory_id = None
        db.delete(subcategory)
        db.commit()
    return subcategory


def create_tag(db: Session, tag: TagCreate):
    db_tag = Tag(name=tag.name)
    db.add(db_tag)
    db.commit()
    db.refresh(db_tag)
    return db_tag


def get_tags(db: Session):
    return db.query(Tag).all()


def delete_tag(db: Session, tag_id: int):
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if tag:
        # Retire le tag de toutes les notes qui l'utilisent avant de le supprimer,
        # pour éviter une entrée orpheline dans la table d'association note_tags
        for note in db.query(Note).all():
            if tag in note.tags:
                note.tags.remove(tag)
        db.delete(tag)
        db.commit()
    return tag


def create_note(db: Session, note: NoteCreate):
    _validate_note_category_fields(db, note)

    db_note = Note(
        title=note.title,
        content=note.content,
        summary=note.summary,
        category_id=note.category_id,
        subcategory_id=note.subcategory_id,
    )

    if note.tag_ids:
        db_note.tags = db.query(Tag).filter(Tag.id.in_(note.tag_ids)).all()

    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    # Recharge la note pour s'assurer que la relation 'tags' est bien peuplée avant la conversion
    db_note = db.query(Note).filter(Note.id == db_note.id).first()
    return _note_to_response(db_note)


def update_note(db: Session, note_id: int, note: NoteCreate):
    db_note = db.query(Note).filter(Note.id == note_id).first()
    if not db_note:
        return None

    _validate_note_category_fields(db, note)

    db_note.title = note.title
    db_note.content = note.content
    db_note.summary = note.summary
    db_note.category_id = note.category_id
    db_note.subcategory_id = note.subcategory_id
    db_note.tags = db.query(Tag).filter(Tag.id.in_(note.tag_ids or [])).all()

    db.commit()
    db.refresh(db_note)
    return _note_to_response(db_note)


def get_notes(db: Session):
    notes = db.query(Note).all()
    return [_note_to_response(note) for note in notes]


def get_note(db: Session, note_id: int):
    note = db.query(Note).filter(Note.id == note_id).first()
    return _note_to_response(note) if note else None


def delete_note(db: Session, note_id: int):
    note = get_note(db, note_id)
    if note:
        db_note = db.query(Note).filter(Note.id == note_id).first()
        if db_note:
            db.delete(db_note)
            db.commit()
    return note