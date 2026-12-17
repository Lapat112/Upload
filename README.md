# Upload Service

Upload Service is a Backend Service responsible for managing data through Upload, Update, and Delete functions. It is developed using **FastAPI** and connects to PostgreSQL and MySQL databases to manage data for the CareerHub and WarehouseManager systems.

# Upload Service Diagram

<img width="1346" height="715" alt="image" src="https://github.com/user-attachments/assets/62a768bc-6075-40f6-b90f-4125aac97eef" />

## Project Structure

```text
UploadCareerHub/
├── .github/
├── src/
│   └── WarehouseManager/
│       └── validation/
│           └── Upload.py
├── Rounting.py
├── .gitattributes
└── Testzone.py
```

## System Overview

This service supports two main systems:

### 1. CareerHub

Responsible for uploading candidate information and storing CV data.

- Receives candidate profile information from API Gateway.
- Stores candidate information in PostgreSQL.
- Generates a UUID to identify CV records.
- Updates the CV image reference using the generated UUID.

### 2. WarehouseManager

Responsible for managing product data through three main functions.

- **Upload:** Adds new product information to the database.
- **Update:** Modifies existing product information.
- **Delete:** Removes product information from the database.

## Technologies Used

- Python
- FastAPI
- PostgreSQL
- MySQL
- Psycopg
- MySQL Connector
- Pydantic
- Uvicorn

## Database Connections

This service connects to two database systems, each serving a different purpose.

| Database | Purpose |
| --- | --- |
| PostgreSQL | Stores CV data and personnel search information. |
| MySQL | Stores and manages WarehouseManager product information. |

## API Endpoints

### CareerHub

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/` | Checks the API service status. |
| POST | `/getinput` | Receives candidate information and saves CV data. |

### WarehouseManager

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/AddProduct` | Adds a new product. |
| DELETE | `/Product/{item_id}` | Deletes product information. |
| PUT | `/Product/{id}` | Updates product information. |

## Installation

Install the required Python libraries using the following command:

```bash
pip install uvicorn mysql-connector-python python-dotenv fastapi "psycopg[binary,pool]" requests
```

## Running the Service

Run the FastAPI application using:

```bash
py Rounting.py
```

Once the service has started, it will be available at:

```text
http://localhost:9500
```

API documentation for testing and inspecting endpoints:

```text
http://localhost:9500/docs
```

## API Integration

This service works with API Gateway to receive requests and forward them to the Backend Service for data processing.

### CareerHub Flow

```yaml
Client
  |
  v
API Gateway
  |
  v
UploadCareerHub (FastAPI)
  |
  v
PostgreSQL
```

### WarehouseManager Flow

```yaml
Client
  |
  v
API Gateway
  |
  v
UploadCareerHub (FastAPI)
  |
  v
MySQL Database
```

## Error Handling

The service uses FastAPI's `HTTPException` to handle errors that occur during API operations.

**Examples of error status codes:**

- `409 Conflict` – Occurs when a duplicate product name already exists in the database.
- `500 Internal Server Error` – Occurs when a database or server operation fails.

## Purpose

This service is designed to separate data management from API Gateway. It is responsible for adding, updating, and deleting data, as well as uploading candidate information and CV records. This allows each system to manage its own data independently and keeps the Backend structure organized and easier to develop and maintain.

# Link Git

### CareerHub
[CareerHub](https://github.com/Lapat112/CareerHub)

### WarehouseManager
[WarehouseManager](https://github.com/Lapat112/WarehouseManager)

### Load-balancer
[Load-balancer](https://github.com/Lapat112/Load-balancer)

### API-Gateway
[API-Gateway](https://github.com/Lapat112/API-Gateway)

### ShowData
[ShowData](https://github.com/Lapat112/ShowData)

### History
[History](https://github.com/Lapat112/History)


# Next Version

<img width="1269" height="547" alt="image" src="https://github.com/user-attachments/assets/ba5dae30-9903-4736-acdf-b8b7e8bffad0" />
