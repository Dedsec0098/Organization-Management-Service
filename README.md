# Organization Management Service

A backend service for managing organizations in a multi-tenant style architecture using FastAPI and MongoDB.

## Features

- Create, Read, Update, Delete (CRUD) organizations.
- Dynamic MongoDB collection creation for each organization.
- Admin authentication using JWT.
- Master Database for global metadata.

## Tech Stack

- **Framework**: FastAPI
- **Database**: MongoDB (Async Motor driver)
- **Authentication**: JWT (PyJWT), Passlib (Bcrypt)
- **Validation**: Pydantic

## Setup Instructions

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd <repository-folder>
    ```

2.  **Create a virtual environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment Variables**:
    Create a `.env` file in the root directory (or use the provided one) with the following content:
    ```env
    MONGODB_URL=mongodb://localhost:27017
    MASTER_DB_NAME=master_db
    SECRET_KEY=your_secret_key_change_me
    ALGORITHM=HS256
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    ```

5.  **Run MongoDB**:
    Ensure you have MongoDB running locally or update `MONGODB_URL` to point to your instance.

6.  **Run the Application**:
    ```bash
    uvicorn app.main:app --reload
    ```

7.  **Access API Documentation**:
    Open your browser and navigate to `http://127.0.0.1:8000/docs` for Swagger UI.

## API Endpoints

### Organization

-   `POST /org/create`: Create a new organization.
-   `GET /org/get`: Get organization details by name.
-   `PUT /org/update`: Update organization details (requires admin auth).
-   `DELETE /org/delete`: Delete an organization (requires admin auth).

### Admin

-   `POST /admin/login`: Admin login to get JWT token.

## Notes on Design Choices & Trade-offs

### Architecture
The system follows a multi-tenant architecture where each organization has its own collection (`org_<name>`) for data isolation, while metadata is stored in a central `organizations` collection in the Master Database.

### Database
-   **MongoDB**: Chosen for its flexibility and schema-less nature, allowing dynamic collection creation and easy scaling.
-   **Motor**: Async driver for non-blocking database operations, essential for high-performance FastAPI apps.

### Authentication
-   **JWT**: Stateless authentication mechanism suitable for REST APIs.
-   **Bcrypt**: Secure password hashing.

### Trade-offs
-   **Collection per Tenant**:
    -   *Pros*: Data isolation, easy to backup/restore per tenant.
    -   *Cons*: Large number of collections can impact MongoDB performance (though it handles thousands well). If millions of tenants, a database-per-tenant or sharding strategy might be better.
-   **Renaming Organizations**:
    -   Renaming involves creating a new collection and moving data, which can be slow for large datasets. In a real-world scenario, an immutable ID should be used for internal references, and the name should just be a property. However, the requirement implied dynamic collection names based on organization name.

### High Level Diagram

```mermaid
graph TD
    Client[Client] -->|HTTP Requests| API[FastAPI Service]
    API -->|Auth & Validation| Auth[Auth Module]
    API -->|CRUD Operations| Service[Org Service]
    Service -->|Metadata| MasterDB[(Master DB\n'organizations' collection)]
    Service -->|Dynamic Data| OrgColl1[(Org Collection\n'org_A')]
    Service -->|Dynamic Data| OrgColl2[(Org Collection\n'org_B')]
```
