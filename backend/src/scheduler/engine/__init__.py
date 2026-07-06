"""Pure scheduling engine — see engine/README.md.

⚠️ Framework-independent: NO imports from FastAPI, SQLAlchemy or any web/DB code.
The engine receives plain Python data structures and returns plain results, so it
can be unit- and property-tested in isolation.
"""
