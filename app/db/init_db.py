from app.db.session import Base, engine
from app.db import models

def create_tablea() -> None:
    Base.metadata.create_all(bind=engine) #Create all registered database tables.

if __name__ == "__main__":
    create_tablea()
    print("Database tables created successfully.")