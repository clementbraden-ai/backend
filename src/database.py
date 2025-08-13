from pymongo import MongoClient
from pymongo.collection import Collection

# --- Database Configuration ---
# In a real application, these should come from environment variables.
MONGO_CONNECTION_STRING = "mongodb://localhost:27017/"
MONGO_DATABASE_NAME = "layout_generator"
JOBS_COLLECTION_NAME = "jobs"


class Database:
    """A singleton class to manage the MongoDB connection."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance.client = MongoClient(MONGO_CONNECTION_STRING)
            cls._instance.db = cls._instance.client[MONGO_DATABASE_NAME]
            cls._instance.jobs_collection = cls._instance.db[JOBS_COLLECTION_NAME]
        return cls._instance

    def get_jobs_collection(self) -> Collection:
        """Returns the collection object for jobs."""
        return self.jobs_collection


# --- Global Database Instance ---
# The application will use this instance to interact with the database.
db_manager = Database()

def get_jobs_collection() -> Collection:
    """A dependency-injection-friendly way to get the jobs collection."""
    return db_manager.get_jobs_collection()
