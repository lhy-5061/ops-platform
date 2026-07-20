# Ops Platform API

Ops Platform API is a minimal Flask application used as the business service
for the cloud-native operations and SRE training project.

The application currently provides basic service information, liveness,
readiness, and version endpoints. It can run with Gunicorn and will later be
deployed with Nginx, Docker Compose, monitoring, logging, and Kubernetes.

## Project Structure

```text
app/
├── README.md
├── requirements.txt
└── src/
    └── ops_app/
        └── app.py
```

## API Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Return basic application information |
| GET | `/healthz` | Check whether the application process is alive |
| GET | `/readyz` | Check whether the application is ready to receive traffic |
| GET | `/api/version` | Return the current application version |

## Local Development

Run the following commands from the root directory of the repository.

Create the Python virtual environment:

```bash
python3 -m venv app/.venv
```

Activate the virtual environment:

```bash
source app/.venv/bin/activate
```

Install the Python dependencies:

```bash
python -m pip install -r app/requirements.txt
```

Start the Flask development server:

```bash
python app/src/ops_app/app.py
```

The application listens on port `5000`.

## Run with Gunicorn

Gunicorn is used as the production WSGI server for the application.

Start Gunicorn with two synchronous workers:

```bash
gunicorn --chdir app/src --bind 0.0.0.0:5000 --workers 2 --access-logfile - ops_app.app:app
```

The command starts one Gunicorn master process and two worker processes.
Access logs are written to standard output so they can later be collected by
Docker and the logging system.

## Verification

Open another WSL terminal and run:

```bash
curl -i http://127.0.0.1:5000/
curl -i http://127.0.0.1:5000/healthz
curl -i http://127.0.0.1:5000/readyz
curl -i http://127.0.0.1:5000/api/version
```

All four endpoints should return HTTP status code `200`.

## Stop the Application

Press `Ctrl+C` in the terminal running the Flask application.

## Production Note

The Flask development server is used only for local development and
verification.

Gunicorn is the production WSGI server for the application. Nginx will be
added as the reverse proxy during the Docker Compose deployment.
