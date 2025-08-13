import uuid
from datetime import datetime
from enum import Enum
from typing import Optional, Dict

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    """Enum for the possible statuses of a layout generation job."""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETE = "COMPLETE"
    FAILED = "FAILED"


class OptimizeFor(str, Enum):
    """Enum for the optimization goal."""
    MAX_YIELD = "max_yield"
    MIN_ROAD = "min_road"


class LayoutMode(str, Enum):
    """Enum for the layout generation mode."""
    HEURISTIC = "heuristic"
    CONSTRAINT_BASED = "constraint_based"


class LayoutOptions(BaseModel):
    """
    Defines the parameters for generating a subdivision layout.
    These options are provided as a JSON string in the multipart request.
    """
    # From original spec
    road_width_ft: float = Field(default=24.0, example=24.0, description="Width of internal subdivision roads in feet.")
    min_lot_size_sqft: float = Field(..., example=10000.0, description="Minimum lot area as per zoning in square feet.")
    setbacks_ft: Dict[str, float] = Field(..., example={"front": 20, "side": 10, "rear": 15}, description="Setback distances in feet.")

    # From new user input
    row_width_ft: float = Field(default=50.0, example=50.0, description="Total right-of-way width in feet.")
    lot_width_ft: float = Field(..., example=70.0, description="Minimum lot frontage requirement in feet.")
    lot_depth_ft: float = Field(..., example=120.0, description="Minimum depth of buildable lots in feet.")
    detention_pct: float = Field(..., example=5.0, description="Percentage of site area to be reserved for detention/greenspace.")
    optimize_for: OptimizeFor = Field(default=OptimizeFor.MAX_YIELD, description="The primary optimization goal.")
    layout_mode: LayoutMode = Field(default=LayoutMode.HEURISTIC, description="The layout generation mode to use.")


class JobResults(BaseModel):
    """Defines the structure for the output results of a completed job."""
    pdf_url: Optional[str] = Field(None, example="https://storage.provider/path/to/plan.pdf?token=...", description="Download URL for the generated PDF plan.")
    svg_url: Optional[str] = Field(None, example="https://storage.provider/path/to/plan.svg?token=...", description="Download URL for the generated SVG plan.")


class Job(BaseModel):
    """
    Represents a layout generation job in the database.
    This model is used for storing and retrieving job information from MongoDB.
    """
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id", description="Unique job identifier.")
    status: JobStatus = Field(JobStatus.PENDING, description="The current status of the job.")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when the job was created.")
    started_at: Optional[datetime] = Field(None, description="Timestamp when the job processing started.")
    completed_at: Optional[datetime] = Field(None, description="Timestamp when the job was completed or failed.")
    options: LayoutOptions = Field(..., description="The options used for the layout generation.")
    results: Optional[JobResults] = Field(None, description="The results of the generation, available when status is COMPLETE.")
    error_message: Optional[str] = Field(None, description="An error message if the job failed.")

    class Config:
        populate_by_name = True # Allows using both 'id' and '_id'
        json_encoders = {datetime: lambda dt: dt.isoformat()}


class JobSubmissionResponse(BaseModel):
    """The response sent back to the client after successfully submitting a job."""
    job_id: str = Field(..., description="The unique ID for the submitted job.")
    status: JobStatus = Field(..., description="The initial status of the job (always PENDING).")
    status_url: str = Field(..., description="The URL to poll for job status updates.")


class JobSubmissionRequest(BaseModel):
    """The request body for submitting a job via a simple JSON endpoint."""
    options: LayoutOptions
    survey_file_content: str = Field(..., description="Base64 encoded content of the survey file.")
