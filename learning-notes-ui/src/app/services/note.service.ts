import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { Category, Note, Subcategory, Tag } from '../models/note';

// Point de passage unique entre les composants Angular et l'API FastAPI (backend/main.py).
// Chaque méthode encapsule un appel HTTP et retourne un Observable, sans logique métier :
// c'est aux composants appelants (ex: App) de s'abonner (subscribe) et de gérer le résultat.
@Injectable({
  providedIn: 'root'
})
export class NoteService {

  private apiUrl = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  // Récupère la liste de toutes les notes (GET /notes)
  getNotes(): Observable<Note[]> {
    return this.http.get<Note[]>(`${this.apiUrl}/notes`);
  }

  // Crée une nouvelle note en base (POST /notes)
  createNote(note: Note): Observable<Note> {
    return this.http.post<Note>(`${this.apiUrl}/notes`, note);
  }

  // Met à jour une note existante identifiée par son id (PUT /notes/{id})
  updateNote(noteId: number, note: Note): Observable<Note> {
    return this.http.put<Note>(`${this.apiUrl}/notes/${noteId}`, note);
  }

  // Supprime une note (DELETE /notes/{id})
  deleteNote(noteId: number): Observable<Note> {
    return this.http.delete<Note>(`${this.apiUrl}/notes/${noteId}`);
  }

  // Récupère la liste de toutes les catégories (GET /categories)
  getCategories(): Observable<Category[]> {
    return this.http.get<Category[]>(`${this.apiUrl}/categories`);
  }

  // Crée une nouvelle catégorie (POST /categories)
  createCategory(category: Category): Observable<Category> {
    return this.http.post<Category>(`${this.apiUrl}/categories`, category);
  }

  // Supprime une catégorie ; le backend détache les notes concernées plutôt que de les supprimer
  deleteCategory(categoryId: number): Observable<Category> {
    return this.http.delete<Category>(`${this.apiUrl}/categories/${categoryId}`);
  }

  // Récupère les sous-catégories, éventuellement filtrées par catégorie (GET /subcategories)
  getSubcategories(categoryId?: number): Observable<Subcategory[]> {
    const url = categoryId != null
      ? `${this.apiUrl}/subcategories?category_id=${categoryId}`
      : `${this.apiUrl}/subcategories`;
    return this.http.get<Subcategory[]>(url);
  }

  // Crée une nouvelle sous-catégorie rattachée à une catégorie (POST /subcategories)
  createSubcategory(subcategory: Subcategory): Observable<Subcategory> {
    return this.http.post<Subcategory>(`${this.apiUrl}/subcategories`, subcategory);
  }

  // Supprime une sous-catégorie ; le backend détache les notes qui la référencent
  deleteSubcategory(subcategoryId: number): Observable<Subcategory> {
    return this.http.delete<Subcategory>(`${this.apiUrl}/subcategories/${subcategoryId}`);
  }

  // Récupère la liste de tous les tags (GET /tags)
  getTags(): Observable<Tag[]> {
    return this.http.get<Tag[]>(`${this.apiUrl}/tags`);
  }

  // Crée un nouveau tag (POST /tags)
  createTag(tag: Tag): Observable<Tag> {
    return this.http.post<Tag>(`${this.apiUrl}/tags`, tag);
  }

  // Supprime un tag ; le backend le retire aussi de toutes les notes qui l'utilisaient
  deleteTag(tagId: number): Observable<Tag> {
    return this.http.delete<Tag>(`${this.apiUrl}/tags/${tagId}`);
  }
}