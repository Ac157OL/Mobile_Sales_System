# Mobile Sales System

This project is essentially a full-stack e-commerce management dashboard built specifically to simulate a backend inventory control and point-of-sale reporting web API. It uses Flask as a robust backend microframework routing robust APIs for inventory interactions.

## Project Essence & API Design

- **Objective**: Manage inventory, process mobile phone sales, register staff sessions via JSON Web Tokens (JWT), and output aggregated sales statistics directly to an admin panel.
- **Architecture**:
  - **Backend**: Python Flask exposes RESTful routes (`/api/sales/`, `/api/products/`), protected by authentication headers, interacting with a scalable database (e.g., MySQL/SQLite via SQLAlchemy).
  - **Frontend**: Subsumes and visualizes the API returns into actionable HTML/JS administrative panels.

## Setup and Execution
1. Install server requirements inside a virtual environment:
   `pip install Flask SQLAlchemy Flask-JWT-Extended`
2. Boot the backend server binding to localhost:
   `python app.py`
3. Hit the service on browser or Postman via `http://localhost:5000/`.
