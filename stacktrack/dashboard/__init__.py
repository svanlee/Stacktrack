"""The dashboard is a static single-page app (dashboard/static/index.html)
served directly by the FastAPI app at "/" -- see app.py. No separate
process, no build step, consistent with index.html's zero-dependency
approach. (The roadmap doc mentions Streamlit as an option; this project
went with a static page instead to avoid adding a heavy dependency.)
"""
