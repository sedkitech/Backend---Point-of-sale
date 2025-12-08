from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import db
from app import routes
from app.core import settings


origins = [
    "http://example.com",
    "http://localhost:3000",
    "http://localhost:8080",
    "http://localhost:4200",
    "http://127.0.0.1:8000",
    "http://127.0.0.1:57853",
]


def include_router(app):
    app.include_router(routes.routes)


def create_tables():
    db.Base.metadata.create_all(bind=db.engine)


def start_application():
    app = FastAPI(title=settings.PROJECT_NAME, version=settings.PROJECT_VERSION)
    create_tables()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    include_router(app)
    return app


app = start_application()


@app.get("/")
def root():
    return {"message": "Root"}
