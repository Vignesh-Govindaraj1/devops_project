# Students Repository for HSLU Module "DevOps"

The repository contains student project work for the HSLU DevOps module. The original game implementations, assets, benchmarks and course tests are retained. Individual ownership of game implementations is not asserted here.

## HTTP service and validation

The AI-assisted maintenance update makes the FastAPI HTTP service independent of its working directory and introduces a liveness endpoint and scoped smoke tests. From the repository root, using Python 3.12:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-service-test.txt
python -m pytest -q test/test_service.py test/test_hangman.py
python -m uvicorn server.py.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/ and http://127.0.0.1:8000/healthz. The latter is a process liveness check, not a game-readiness check. The service-specific files pin direct dependencies (and Starlette); the original broader course requirements remain unchanged. Smoke CI checks HTTP pages, static files and the existing Hangman logic tests; it does not exercise gameplay over WebSockets or the legacy Battleship/Dog/Uno benchmarks. In a local Python 3.12.16 audit, the scoped suite passed 17 tests; running all discovered tests yielded 57 passed and 7 failed (3 Battleship and 4 Dog). Running only the unchanged course tests reproduced the same 7 failures (46 passed). These failures remain open maintenance work, not skipped or marked passing. The scoped tests also emitted one Starlette TestClient deprecation warning. Some WebSocket routes are incomplete or reference missing interfaces/data; this is a local educational demo, not a production-ready public server.

## Original course instructions

The following commands are all meant to be executed in the root directory of the project.

## Mac/Linux

### Run your Script

For example, the hangman.py script

```
source ../.venv/bin/activate # if not already activated
export PYTHONPATH=$(pwd)
python server/py/hangman.py
```

### Run the Benchmark

```
source ../.venv/bin/activate # if not already activated
export PYTHONPATH=$(pwd)
python benchmark/benchmark_hangman.py python hangman.Hangman # or battleship.Battleship
```

### Start the Server

```
source ../.venv/bin/activate # if not already activated
uvicorn server.py.main:app --reload
```

Open up your browser and go to http://localhost:8000

## Windows

### Run your Script

For example, the hangman.py script

```
"../.venv\Scripts\activate" # if not already activated
set PYTHONPATH=%cd%
python server/py/hangman.py
```

### Run the Benchmark

```
"../.venv\Scripts\activate" # if not already activated
set PYTHONPATH=%cd%
python benchmark/benchmark_hangman.py python hangman.Hangman # or battleship.Battleship
```

### Start the Server

```
"../.venv\Scripts\activate" # if not already activated
uvicorn server.py.main:app --reload
start chrome http://localhost:8000
```

### Additional Notes Nick

#### Run Dog Benchmark (with Python on Mac)

```
python benchmark/benchmark_dog.py python dog.Dog
```

#### Run Dog Test (on Mac)

```
python test/test_dog.py
```

The Benchmark File `benchmark_dog.py` contains many helper functions which need to be copied to the test file `test_dog.py` to pass some of the tests.

Helper functions are marked with the comment `# helper functions our code needs to run` at the end of the file.
