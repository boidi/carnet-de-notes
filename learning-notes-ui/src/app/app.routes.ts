import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', redirectTo: 'notes', pathMatch: 'full' },
  { path: 'notes', loadComponent: () => import('./notes-page/notes-page').then((m) => m.NotesPage) },
  { path: 'categories', loadComponent: () => import('./categories-page/categories-page').then((m) => m.CategoriesPage) },
  { path: '**', redirectTo: 'notes' }
];
