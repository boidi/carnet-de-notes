import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { Category, Subcategory, Tag } from '../models/note';
import { NoteService } from '../services/note.service';

// Vue de gestion des catégories (+ sous-catégories) et des tags, indépendante de la création
// de notes. Ne s'occupe que du CRUD de ces trois entités.
@Component({
  selector: 'app-categories-page',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './categories-page.html',
  styleUrl: './categories-page.css'
})
export class CategoriesPage implements OnInit {
  categories: Category[] = [];
  subcategories: Subcategory[] = [];
  tags: Tag[] = [];
  statusMessage = '';

  newCategoryName = '';
  newCategoryDescription = '';
  newTagName = '';

  // Champ de saisie "nouvelle sous-catégorie" par catégorie (clé = id de la catégorie)
  newSubcategoryNameByCategory: Record<number, string> = {};

  constructor(private noteService: NoteService) {}

  ngOnInit(): void {
    this.loadData();
  }

  loadData(): void {
    this.noteService.getCategories().subscribe({
      next: (data) => (this.categories = data),
      error: () => (this.statusMessage = 'Erreur : impossible de charger les catégories')
    });
    this.noteService.getSubcategories().subscribe({
      next: (data) => (this.subcategories = data),
      error: () => (this.statusMessage = 'Erreur : impossible de charger les sous-catégories')
    });
    this.noteService.getTags().subscribe({
      next: (data) => (this.tags = data),
      error: () => (this.statusMessage = 'Erreur : impossible de charger les tags')
    });
  }

  // Sous-catégories d'une catégorie donnée, pour l'affichage imbriqué dans la liste des catégories
  subcategoriesFor(categoryId?: number): Subcategory[] {
    return this.subcategories.filter((sub) => sub.category_id === categoryId);
  }

  addCategory(): void {
    const name = this.newCategoryName.trim();
    if (!name) {
      return;
    }

    const description = this.newCategoryDescription.trim();

    this.noteService.createCategory({ name, description }).subscribe({
      next: () => {
        this.newCategoryName = '';
        this.newCategoryDescription = '';
        this.statusMessage = 'Catégorie enregistrée';
        this.loadData();
      },
      error: () => (this.statusMessage = "Erreur : la catégorie n'a pas pu être enregistrée")
    });
  }

  removeCategory(categoryId?: number): void {
    if (!categoryId) {
      return;
    }

    this.noteService.deleteCategory(categoryId).subscribe({
      next: () => {
        this.statusMessage = 'Catégorie supprimée (ses notes ont été réassignées à "Sans catégorie")';
        this.loadData();
      },
      error: () => (this.statusMessage = "Erreur : la catégorie n'a pas pu être supprimée")
    });
  }

  addSubcategory(categoryId?: number): void {
    if (!categoryId) {
      return;
    }

    const name = (this.newSubcategoryNameByCategory[categoryId] ?? '').trim();
    if (!name) {
      return;
    }

    this.noteService.createSubcategory({ name, category_id: categoryId }).subscribe({
      next: () => {
        this.newSubcategoryNameByCategory[categoryId] = '';
        this.statusMessage = 'Sous-catégorie enregistrée';
        this.loadData();
      },
      error: () => (this.statusMessage = "Erreur : la sous-catégorie n'a pas pu être enregistrée")
    });
  }

  removeSubcategory(subcategoryId?: number): void {
    if (!subcategoryId) {
      return;
    }

    this.noteService.deleteSubcategory(subcategoryId).subscribe({
      next: () => {
        this.statusMessage = 'Sous-catégorie supprimée';
        this.loadData();
      },
      error: () => (this.statusMessage = "Erreur : la sous-catégorie n'a pas pu être supprimée")
    });
  }

  addTag(): void {
    const name = this.newTagName.trim();
    if (!name) {
      return;
    }

    this.noteService.createTag({ name }).subscribe({
      next: () => {
        this.newTagName = '';
        this.statusMessage = 'Tag enregistré';
        this.loadData();
      },
      error: () => (this.statusMessage = "Erreur : le tag n'a pas pu être enregistré")
    });
  }

  removeTag(tagId?: number): void {
    if (!tagId) {
      return;
    }

    this.noteService.deleteTag(tagId).subscribe({
      next: () => {
        this.statusMessage = 'Tag supprimé';
        this.loadData();
      },
      error: () => (this.statusMessage = "Erreur : le tag n'a pas pu être supprimé")
    });
  }
}
