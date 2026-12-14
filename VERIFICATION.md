# Verification

Intentional packaging fault: the image command imports `clinicdesk:app`, but the module is `main.py`. The image builds; container startup fails with an import error. Preserve this Dockerfile. Verify the app with a temporary Dockerfile outside this directory that installs requirements, copies this source, and starts `uvicorn main:app`; remove that temporary file after. `pytest -q` covers SQLite health, CRUD, validation, and 404 behavior.
