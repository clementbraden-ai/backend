import json
from typing import Dict

from fastapi import (
    FastAPI,
    BackgroundTasks,
    UploadFile,
    File,
    Form,
    HTTPException,
    status,
    Depends,
    Request,
)
from pydantic import ValidationError
from pymongo.collection import Collection

from .database import get_jobs_collection
from .models import (
    Job,
    LayoutOptions,
    JobSubmissionResponse,
    JobStatus,
)
from .processing import generate_layout


app = FastAPI(
    title="Subdivision Layout API",
    description="An API for generating subdivision layouts from geospatial data.",
    version="1.0.0",
)


@app.get("/")
def read_root():
    """A welcome message for the API root."""
    return {"message": "Welcome to the Subdivision Layout API!"}


from .models import JobSubmissionRequest

# TODO: For production, replace FastAPI's BackgroundTasks with a more robust
# solution like Celery that uses separate worker processes. This will prevent
# long-running, CPU-intensive geospatial tasks from blocking the server.
@app.post(
    "/v1/layouts",
    response_model=JobSubmissionResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def submit_layout_generation_job(
    request: Request,
    background_tasks: BackgroundTasks,
    submission: JobSubmissionRequest,
    jobs_collection: Collection = Depends(get_jobs_collection),
):
    """
    Accepts a JSON body with layout options and file content, and submits a new job.
    """
    print("ENTERING ENDPOINT")

    # 1. Data is already validated by Pydantic. Create a new job.
    new_job = Job(options=submission.options)
    jobs_collection.insert_one(new_job.dict(by_alias=True))

    # 2. Add the generation task to the background
    # In a real scenario, we would decode the base64 content.
    file_content = submission.survey_file_content.encode('utf-8')
    background_tasks.add_task(generate_layout, new_job.id, file_content, submission.options.dict())

    # 4. Construct the response
    status_url = request.url_for("get_job_status_and_result", job_id=new_job.id)

    return JobSubmissionResponse(
        job_id=new_job.id,
        status=JobStatus.PENDING,
        status_url=str(status_url),
    )


@app.get("/v1/layouts/{job_id}", response_model=Job, name="get_job_status_and_result")
async def get_job_status_and_result(
    job_id: str, jobs_collection: Collection = Depends(get_jobs_collection)
):
    """
    Retrieves the status and results of a specific layout generation job.
    """
    job_data = jobs_collection.find_one({"_id": job_id})

    if job_data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with id '{job_id}' not found.",
        )

    return job_data
