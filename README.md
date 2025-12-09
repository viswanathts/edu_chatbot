# Edu Chatbot

Minimal educational QA chatbot that processes customer documents into a vector store
and serves a FastAPI app for asking questions. Source code is under the `src/` directory.

## What to include in Git

- `src/` — application source code (include this)
- `customers/*/documents/` — optional content you want tracked

Do NOT include large files or local environments in the repo. See `.gitignore`.

## Quick start (Windows PowerShell)

1. Create a virtual environment and activate it:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

3. Run the app with Uvicorn:

```powershell
uvicorn src.app:app --reload --host 0.0.0.0 --port 8000
```

4. Open a browser to http://localhost:8000

## Notes
- Large model files (e.g. in `models/`) and vector DB files (`customers/*/vectordb/`) are
  intentionally excluded from `requirements.txt` and should be stored outside Git or
  with Git LFS / external storage.
- If you use document loaders that rely on `unstructured` or other heavy dependencies,
  you may need additional system packages.

## Contact
If you want, I can also add a `.gitignore` and initial commit for you.
