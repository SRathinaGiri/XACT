# XACT

XACT is a comprehensive costing tool designed for structured financial calculations, formulas, scenarios, and worksheet management. It features a robust Python backend powered by FastAPI and SQLAlchemy, alongside a modern React-based frontend.

## Prerequisites

Before setting up the project, make sure you have the following installed on your system:
- **Python**: Version 3.8 or higher.
- **Node.js**: Version 18 or higher (along with `npm`).

---

## Backend Setup

The backend handles the core calculations, database operations, and API routing.

### 1. Create a Virtual Environment

It is recommended to use a virtual environment to manage dependencies:

```bash
python -m venv venv
```

Activate the virtual environment:
- On Linux/macOS:
  ```bash
  source venv/bin/activate
  ```
- On Windows:
  ```bash
  venv\Scripts\activate
  ```

### 2. Install Dependencies

Install the required Python packages using `pip`:

```bash
pip install -r requirements.txt
```

### 3. Seed the Database

Initialize the SQLite database with the necessary schema and sample data:

```bash
python seed_db.py
```
*This command creates an SQLite database (`xact.db`) in the root directory and populates it with some base configurations.*

### 4. Run the Backend Server

Start the FastAPI development server using `uvicorn`:

```bash
uvicorn main:app --reload
```
By default, the server will run on `http://127.0.0.1:8000`. You can visit `http://127.0.0.1:8000/docs` to view the interactive API documentation (Swagger UI).

---

## Frontend Setup

The frontend provides the interactive user interface to interact with the XACT costing engine.

### 1. Navigate to the Frontend Directory

From the root directory of the project, navigate to the `frontend` folder:

```bash
cd frontend
```

### 2. Install Dependencies

Install the Node.js dependencies via npm:

```bash
npm install
```

### 3. Start the Development Server

Run the Vite development server:

```bash
npm run dev
```

The terminal will provide a local URL (usually `http://localhost:5173`) where you can view and use the XACT frontend application.

---

## Architecture Overview
- **Backend:** FastAPI, SQLAlchemy (Async), aiosqlite, and Asteval for dynamic formula parsing and calculation.
- **Database:** SQLite (`xact.db`).
- **Frontend:** React, Vite, React Router, and Axios for handling API requests to the backend.
