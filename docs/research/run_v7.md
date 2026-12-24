# Run Farm Twin in VS Code

Open PowerShell in the repository root and run

```powershell
code .
.\scripts\run_all.ps1
```

The launcher starts PostGIS, applies forward migrations, seeds the illustrative
Jodhpur demo, and starts the API, worker and frontend. Open
http://127.0.0.1:5173 if the browser does not open automatically. Demo
credentials are stored in the ignored `.env.local-credentials` file.
Keep that file private.

Stop the application processes while keeping the database running with

```powershell
.\scripts\stop_all.ps1
```

## Resume a bounded synthetic study

Create a local JSON configuration with the following content.

```json
{"study":"FT03","mode":"smoke","seed":20261214,"repetitions":3}
```

If saved as `study-config.json`, run

```powershell
.\.venv311\Scripts\python.exe -m farm_twin.research.study_batch --config study-config.json --directory artifacts/research/example --max-seconds 60
```

Run the same command again to resume. The time limit is checked before each
unit. A unit already running may exceed the time budget. Completed result and
manifest hashes are checked on resume. Older checkpoints verify the result
hash referenced by their manifest, since they lack a manifest hash.
Use a separate directory for each configuration and avoid concurrent writers.

## Rebuild the books

The supplied source volumes are expected in the user's Downloads directory.
Use `--source-dir` to select another location.

```powershell
.\.venv311\Scripts\python.exe tools/build_farm_twin_v7.py
```

The generator also uses the existing V2 companion PDFs in `output/pdf`.
Its output manifest records page counts and SHA-256 hashes.
