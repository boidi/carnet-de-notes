import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { Category, Note, Subcategory, Tag } from '../models/note';
import { NoteService } from '../services/note.service';

// Sentinelle utilisée dans le <select> catégorie pour distinguer "créer une nouvelle
// catégorie" d'un id numérique réel, sans polluer le typage de Note.category_id.
const NEW_CATEGORY_OPTION = '__new__';

// Vue de création/édition de notes : formulaire (catégorie obligatoire, sous-catégorie
// facultative filtrée par catégorie, tags) + liste des notes avec filtres.
@Component({
  selector: 'app-notes-page',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './notes-page.html',
  styleUrl: './notes-page.css'
})
export class NotesPage implements OnInit {
  readonly newCategoryOptionValue = NEW_CATEGORY_OPTION;

  categories: Category[] = [];
  tags: Tag[] = [];
  notes: Note[] = [];
  subcategoryOptions: Subcategory[] = [];
  statusMessage = '';

  searchCategory = '';
  searchTag = '';
  editingNoteId: number | null = null;

  selectedCategoryOption = '';
  creatingNewCategory = false;
  newCategoryName = '';
  newCategoryDescription = '';

  newNote: Note = this.blankNote();

  constructor(private noteService: NoteService) {}

  ngOnInit(): void {
    this.loadData();
  }

  loadData(): void {
    this.noteService.getCategories().subscribe({
      next: (data) => (this.categories = data),
      error: () => (this.statusMessage = 'Erreur : impossible de charger les catégories (backend indisponible ?)')
    });
    this.noteService.getTags().subscribe({
      next: (data) => (this.tags = data),
      error: () => (this.statusMessage = 'Erreur : impossible de charger les tags (backend indisponible ?)')
    });
    this.noteService.getNotes().subscribe({
      next: (data) => {
        this.notes = data;
        this.statusMessage = 'Données chargées';
      },
      error: () => (this.statusMessage = 'Erreur : impossible de charger les notes (backend indisponible ?)')
    });
  }

  private blankNote(): Note {
    return {
      title: '',
      content: '',
      summary: '',
      category_id: 0,
      subcategory_id: null,
      tag_ids: []
    };
  }

  // Déclenché au changement du <select> catégorie du formulaire de note
  onCategoryOptionChange(): void {
    if (this.selectedCategoryOption === NEW_CATEGORY_OPTION) {
      this.creatingNewCategory = true;
      return;
    }

    this.creatingNewCategory = false;
    this.newNote.category_id = Number(this.selectedCategoryOption);
    this.onCategoryChanged();
  }

  // La sous-catégorie précédemment choisie peut ne plus appartenir à la nouvelle catégorie :
  // on réinitialise et on recharge la liste des sous-catégories pour cette catégorie
  onCategoryChanged(): void {
    this.newNote.subcategory_id = null;
    this.subcategoryOptions = [];

    if (!this.newNote.category_id) {
      return;
    }

    this.noteService.getSubcategories(this.newNote.category_id).subscribe({
      next: (data) => (this.subcategoryOptions = data),
      error: () => (this.statusMessage = 'Erreur : impossible de charger les sous-catégories')
    });
  }

  // Formulaire inline "+ Nouvelle catégorie…" révélé depuis le <select> catégorie
  createInlineCategory(): void {
    const name = this.newCategoryName.trim();
    if (!name) {
      return;
    }

    const description = this.newCategoryDescription.trim();

    this.noteService.createCategory({ name, description }).subscribe({
      next: (created) => {
        this.categories = [...this.categories, created];
        this.newNote.category_id = created.id!;
        this.selectedCategoryOption = String(created.id);
        this.creatingNewCategory = false;
        this.newCategoryName = '';
        this.newCategoryDescription = '';
        this.onCategoryChanged();
      },
      error: () => (this.statusMessage = "Erreur : la catégorie n'a pas pu être créée")
    });
  }

  toggleTag(tagId: number): void {
    const current = this.newNote.tag_ids ?? [];
    this.newNote.tag_ids = current.includes(tagId)
      ? current.filter((id) => id !== tagId)
      : [...current, tagId];
  }

  saveNote(): void {
    if (!this.newNote.title.trim() || !this.newNote.content.trim()) {
      return;
    }

    if (!this.newNote.category_id) {
      this.statusMessage = 'Choisissez ou créez une catégorie avant d\'enregistrer';
      return;
    }

    const request = this.editingNoteId != null
      ? this.noteService.updateNote(this.editingNoteId, this.newNote)
      : this.noteService.createNote(this.newNote);

    request.subscribe({
      next: () => {
        this.resetNoteForm();
        this.statusMessage = this.editingNoteId != null ? 'Note mise à jour' : 'Saisie bien enregistrée';
        this.loadData();
      },
      error: () => (this.statusMessage = "Erreur : la saisie n'a pas pu être enregistrée")
    });
  }

  editNote(note: Note): void {
    this.editingNoteId = note.id ?? null;
    this.newNote = {
      ...note,
      tag_ids: note.tag_ids ?? []
    };
    this.selectedCategoryOption = String(note.category_id);
    this.creatingNewCategory = false;
    this.onCategoryChanged();
    // onCategoryChanged() vide subcategory_id ; on le restaure après coup pour l'édition
    this.newNote.subcategory_id = note.subcategory_id ?? null;
  }

  resetNoteForm(): void {
    this.editingNoteId = null;
    this.newNote = this.blankNote();
    this.selectedCategoryOption = '';
    this.creatingNewCategory = false;
    this.subcategoryOptions = [];
  }

  removeNote(noteId?: number): void {
    if (!noteId) {
      return;
    }

    this.noteService.deleteNote(noteId).subscribe({
      next: () => {
        this.statusMessage = 'Note supprimée';
        this.loadData();
      },
      error: () => (this.statusMessage = "Erreur : la note n'a pas pu être supprimée")
    });
  }

  get filteredNotes(): Note[] {
    return this.notes.filter((note) => {
      const matchesCategory = this.searchCategory
        ? note.category_id?.toString() === this.searchCategory
        : true;
      const matchesTag = this.searchTag
        ? (note.tag_ids ?? []).includes(Number(this.searchTag))
        : true;
      return matchesCategory && matchesTag;
    });
  }
}
