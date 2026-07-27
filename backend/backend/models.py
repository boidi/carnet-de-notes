# Modèles ORM SQLAlchemy : chaque classe correspond à une table SQLite.
# Base.metadata.create_all() (appelé dans main.py) crée ces tables au démarrage si elles n'existent pas.
from sqlalchemy import Column, Integer, String, Text, ForeignKey, Table
from sqlalchemy.orm import relationship

from database import Base


# Table d'association pour la relation many-to-many entre notes et tags
# (une note peut avoir plusieurs tags, un tag peut être utilisé par plusieurs notes)
note_tag_association = Table(
    "note_tags",
    Base.metadata,
    Column("note_id", Integer, ForeignKey("notes.id"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
)


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    # Une catégorie peut regrouper plusieurs notes (relation one-to-many)
    notes = relationship("Note", back_populates="category")
    # cascade="all, delete-orphan" : supprimer une catégorie supprime ses sous-catégories
    subcategories = relationship("Subcategory", back_populates="category", cascade="all, delete-orphan")


class Subcategory(Base):
    __tablename__ = "subcategories"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    # Une sous-catégorie appartient obligatoirement à une seule catégorie parente
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)

    category = relationship("Category", back_populates="subcategories")
    notes = relationship("Note", back_populates="subcategory")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)

    notes = relationship("Note", secondary=note_tag_association, back_populates="tags")


class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True)
    title = Column(String(255))
    content = Column(Text)
    summary = Column(Text)

    # nullable=True côté base pour rester compatible avec les données existantes et éviter
    # une migration de table SQLite ; le caractère obligatoire est appliqué par l'API (schemas.py)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    # Sous-catégorie facultative, qui doit appartenir à la même catégorie que la note
    # (vérifié dans crud.py, une simple FK ne suffit pas à garantir cette cohérence)
    subcategory_id = Column(Integer, ForeignKey("subcategories.id"), nullable=True)

    category = relationship("Category", back_populates="notes")
    subcategory = relationship("Subcategory", back_populates="notes")
    tags = relationship("Tag", secondary=note_tag_association, back_populates="notes")
