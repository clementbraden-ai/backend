import time
from datetime import datetime

from bson import ObjectId

from .database import get_jobs_collection
from .models import JobStatus, JobResults


def generate_layout(job_id: str, file_content: bytes, options: dict):
    """
    A placeholder function that simulates the actual layout generation.
    """
    jobs_collection = get_jobs_collection()
    print(f"[{job_id}] - Starting layout generation...")

    try:
        # 1. Update job status to PROCESSING
        jobs_collection.update_one(
            {"_id": job_id},
            {
                "$set": {
                    "status": JobStatus.PROCESSING,
                    "started_at": datetime.utcnow(),
                }
            },
        )

        # 2. Simulate the core processing work
        print(f"[{job_id}] - Simulating geospatial calculations for 15 seconds...")
        time.sleep(15)
        print(f"[{job_id}] - Geospatial calculations finished.")

        # 3. Simulate creating and uploading output files
        results = JobResults(
            pdf_url=f"https://fake-storage.com/results/{job_id}/plan.pdf",
            svg_url=f"https://fake-storage.com/results/{job_id}/plan.svg",
        )

        # 4. Update job status to COMPLETE
        jobs_collection.update_one(
            {"_id": job_id},
            {
                "$set": {
                    "status": JobStatus.COMPLETE,
                    "completed_at": datetime.utcnow(),
                    "results": results.dict(),
                }
            },
        )
        print(f"[{job_id}] - Job successfully completed.")

    except Exception as e:
        print(f"[{job_id}] - An error occurred: {e}")
        # Update job status to FAILED
        jobs_collection.update_one(
            {"_id": job_id},
            {
                "$set": {
                    "status": JobStatus.FAILED,
                    "completed_at": datetime.utcnow(),
                    "error_message": f"An unexpected error occurred: {str(e)}",
                }
            },
        )
        print(f"[{job_id}] - Job marked as FAILED.")
