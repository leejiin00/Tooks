# Architecture — App de recommandation de tenues

## 1. Vision globale
Progressive Web App (PWA) permettant à un utilisateur de digitaliser sa garde-robe pour obtenir des recommandations de looks pertinents. Vision par ordinateur pour l'ingestion des vêtements, moteur de recommandation vectoriel pour le matching.

## 2. Stack technique
- **Frontend (UI/UX)** : Vue 3 + Vite (PWA). `Pinia` pour le state management (dressing en mémoire côté client). Accès caméra via API web standard (`<input type="file" capture="camera">`)
- **BaaS & BDD** : Supabase
  - PostgreSQL + `pgvector` pour les embeddings
  - Supabase Auth pour la gestion des utilisateurs
  - Supabase Storage pour les images
- **Backend ML / API** : Python + FastAPI, microservice dédié au calcul lourd (détourage, embeddings, matching)
- **Data Science & Vision** : PyTorch / HuggingFace Transformers (CLIP, ResNet), `rembg` (détourage)

## 3. Pipeline de traitement de la donnée
1. **Upload & UI** : l'utilisateur prend un vêtement en photo via l'interface web mobile Vue 3
2. **Traitement ML (FastAPI)** : suppression du fond, centrage, conversion WebP, extraction embedding + tags (couleur, catégorie)
3. **Stockage (Supabase)** : image WebP → Storage ; URL, tags, embedding → PostgreSQL ; store Pinia mis à jour côté client
4. **Recommandation** : requête de similarité cosinus (RPC Supabase ou FastAPI) entre vêtements utilisateur et combinaisons de référence → résultat renvoyé au frontend

## 4. Schéma de données initial (Supabase)
- **User** : géré nativement par Supabase Auth (`auth.users`)
- **ClothingItem** : `id` (UUID), `user_id` (FK), `image_url`, `category`, `color`, `embedding_vector` (`vector(n)`)
- **ReferenceLook** : `id` (UUID), `description`, `style_tags`, `component_embeddings`
- **OutfitSuggestion** : `id` (UUID), `user_id` (FK), `list_of_item_ids`, `match_score`

## 5. Roadmap MVP
1. Init repo (Vue 3 + Vite, FastAPI) + config Supabase (Auth, Storage, pgvector)
2. Frontend : prise de photo + configuration du store Pinia
3. Backend FastAPI : script de traitement d'image (détourage + conversion WebP)
4. Backend FastAPI : génération d'embedding + insertion Supabase
5. Frontend : affichage de la grille de vêtements (Pinia/Supabase)
6. Algorithme de recommandation + affichage des looks suggérés
