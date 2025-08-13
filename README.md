# Subdivision Layout API

This project is a FastAPI-based backend engine for generating conceptual subdivision layouts from geospatial data. It accepts a site boundary file and a set of parameters, and asynchronously generates a layout, providing job status tracking and final results via a RESTful API.

## Project Structure

- `src/`: Contains the main application source code.
  - `main.py`: The main FastAPI application file, defining the API endpoints.
  - `database.py`: Handles the connection to the MongoDB database.
  - `models.py`: Defines the Pydantic data models for the API.
  - `processing.py`: Contains the (currently placeholder) logic for the layout generation.
- `requirements.txt`: Lists the Python dependencies for the project.

## Setup and Installation

### Prerequisites

- Python 3.9+
- A running MongoDB instance on `mongodb://localhost:27017/`.

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-name>
    ```

2.  **Create and activate a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate
    # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install the required dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Running the Application

To run the FastAPI server locally, use `uvicorn`:

```bash
uvicorn src.main:app --reload
```

The `--reload` flag enables hot-reloading, which is useful for development. The server will be available at `http://127.0.0.1:8000`.

## API Endpoints

You can access the auto-generated API documentation at `http://127.0.0.1:8000/docs` (Swagger UI) or `http://127.0.0.1:8000/redoc` (ReDoc).

### `POST /v1/layouts`

Submits a new layout generation job.

-   **Request Body:** `application/json`
    -   `options`: A JSON object with layout parameters. See the `/docs` page for the full `LayoutOptions` schema.
    -   `survey_file_content`: A string containing the base64-encoded content of the survey file (e.g., GeoJSON).

-   **Success Response:** `202 Accepted`
    ```json
    {
      "job_id": "a1b2c3d4-e5f6-7890-g1h2-i3j4k5l6m7n8",
      "status": "PENDING",
      "status_url": "/v1/layouts/a1b2c3d4-e5f6-7890-g1h2-i3j4k5l6m7n8"
    }
    ```

### `GET /v1/layouts/{job_id}`

Retrieves the status and results for a specific job.

-   **Success Response:** `200 OK`
    ```json
    {
      "id": "a1b2c3d4-e5f6-7890-g1h2-i3j4k5l6m7n8",
      "status": "COMPLETE",
      "created_at": "2025-08-11T10:00:00Z",
      "started_at": "2025-08-11T10:00:05Z",
      "completed_at": "2025-08-11T10:00:20Z",
      "options": { ... },
      "results": {
        "pdf_url": "https://fake-storage.com/results/.../plan.pdf",
        "svg_url": "https://fake-storage.com/results/.../plan.svg"
      },
      "error_message": null
    }
    ```
