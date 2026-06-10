

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-b3dcb8f1f02346d9a3a09da5d97469d6-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEwNjU2NjksInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhZmM5LTUyMDEtN2IwZC1iZjViLWIxNmJkYjI2ZTljZCJdfSwicnciOnsibnMiOlsiMDE5ZWFmYzktNTIwMS03YjBkLWJmNWItYjE2YmRiMjZlOWNkIl19fSwicmlkIjoiNjBkNjk4YWUtZGFkMS00OWFjLWJkMTktMWYxYmMxZjNjMmEzIn0.jO4O1jpj-7IrILvgvfqpNwUj8PS2d7Zf-9PNgE5VapBmXI2A6pqYEAUXIdAGMgYMryWJbahRnFcaIbRi8tycBA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

