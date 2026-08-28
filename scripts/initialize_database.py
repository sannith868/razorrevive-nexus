from models.database import DATABASE_FILE, create_database
if __name__=="__main__":
    create_database(); print("RazorRevive database initialized"); print(f"Database: {DATABASE_FILE}")

