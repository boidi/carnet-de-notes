export interface Category {
  id?: number;
  name: string;
  description?: string | null;
}

export interface Tag {
  id?: number;
  name: string;
}

export interface Subcategory {
  id?: number;
  name: string;
  category_id: number;
}

export interface Note {
  id?: number;
  title: string;
  content: string;
  summary?: string;
  category_id: number; // obligatoire : toute note doit être rattachée à une catégorie
  subcategory_id?: number | null;
  tag_ids?: number[];
}