from app.database.session import engine
from app.database.base import Base
from app.database import models

def create_table():
    print("Registered tables:", Base.metadata.tables.keys())

    Base.metadata.create_all(bind=engine)

    print("Tables created successfully!")

if __name__ == "__main__":
    create_table()
    

