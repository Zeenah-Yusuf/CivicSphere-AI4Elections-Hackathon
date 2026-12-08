# Contributing and Code Style

- **Branching:** `main` is stable and deployable. Work on `feat/<name>` branches and open a pull request with one reviewer.
- **Commits:** imperative, small, one change each ("Add receipt outcome note").
- **Python (backend):** PEP 8, type hints on public functions, docstrings on modules and services. Tests with `pytest` (`cd backend && python -m pytest`). Line endings are LF (`.gitattributes`).
- **Frontend:** TypeScript, components in `frontend/src/components`, all user-facing text through the i18n dictionary, every icon paired with a text label.
- **Secrets:** environment variables in `.env` (gitignored). Never commit keys, connection strings or the admin key. `backend/.env.example` holds placeholders only.
- **Data:** no personal data in the repo. Voice clips (`voice_test/`), review workbooks (`review/`) and local models (`models/`) are gitignored.
- **Dependencies:** pinned in `backend/requirements.txt`; prefer maintained, permissively licensed libraries.
- **Docs:** update `docs/project/API_REFERENCE.md` and the README with every behaviour change.
- **Content changes:** any change to an answer, citation or translation needs source review (Precious) or native-speaker review, then `python -m scripts.embed_all` and a re-run of the question sets.
- **Deploying:** run `backend/compare_vm.ps1` before and after copying files to the server, so the server and repo stay identical.
- **Licence:** MIT for code; CC BY 4.0 for documents and team-created data.
- **AI assistance:** note in the README which parts were AI-assisted and how they were verified.
