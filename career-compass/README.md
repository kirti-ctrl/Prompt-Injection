# Career Compass

A web interface for the Intelligent Career Guidance Agent. It collects interests,
skills, favourite subjects, and preferred work styles, then shows career matches
using the project's transparent weighted scoring engine.

## Run locally

From this directory, install the engine dependencies and start the web server:

```powershell
pip install pandas matplotlib
python web_server.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in a browser. Stop the
server with `Ctrl+C`.

The recommendations are an educational starting point, not a professional
assessment or a guarantee of career suitability.
