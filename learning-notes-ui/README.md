# Learning Notes

Application de prise de notes avec catégories et tags, composée d'un backend FastAPI (`backend/`) et d'un frontend Angular (`frontend/learning-notes-ui/`), reliés à une base SQLite (`learning_notes.db` à la racine du projet).

## Lancer le backend

Depuis le dossier `backend/` :

```bash
cd backend
uvicorn main:app --reload
```

- API disponible sur `http://localhost:8000` (routes `/notes`, `/categories`, `/tags`)
- Documentation interactive : `http://localhost:8000/docs`
- Arrêt : `Ctrl+C` dans le terminal où le serveur tourne

Si besoin de retrouver puis arrêter un serveur backend lancé en arrière-plan (Windows) :

```bash
powershell -Command "Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess"  
powershell -Command "Stop-Process -Id <PID> -Force"
```

## Lancer le frontend

Depuis le dossier `frontend/learning-notes-ui/` :

```bash
cd frontend/learning-notes-ui
npm start
```

(équivalent à `ng serve`)

- Application disponible sur `http://localhost:4200`
- Rechargement automatique à chaque modification des fichiers source
- Le backend doit être démarré avant, sinon les données ne se chargeront pas

Pour arrêter un serveur frontend lancé en arrière-plan (Windows) :

```bash
netstat -ano | findstr :4200
tasklist /FI "PID eq <PID>"
taskkill /PID <PID> /F
```

---

# LearningNotesUi

This project was generated using [Angular CLI](https://github.com/angular/angular-cli) version 21.2.8.

## Development server

To start a local development server, run:

```bash
ng serve
```

Once the server is running, open your browser and navigate to `http://localhost:4200/`. The application will automatically reload whenever you modify any of the source files.

## Code scaffolding

Angular CLI includes powerful code scaffolding tools. To generate a new component, run:

```bash
ng generate component component-name
```

For a complete list of available schematics (such as `components`, `directives`, or `pipes`), run:

```bash
ng generate --help
```

## Building

To build the project run:

```bash
ng build
```

This will compile your project and store the build artifacts in the `dist/` directory. By default, the production build optimizes your application for performance and speed.

## Running unit tests

To execute unit tests with the [Vitest](https://vitest.dev/) test runner, use the following command:

```bash
ng test
```

## Running end-to-end tests

For end-to-end (e2e) testing, run:

```bash
ng e2e
```

Angular CLI does not come with an end-to-end testing framework by default. You can choose one that suits your needs.

## Additional Resources

For more information on using the Angular CLI, including detailed command references, visit the [Angular CLI Overview and Command Reference](https://angular.dev/tools/cli) page.
