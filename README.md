# TechVault Inventory API

A RESTful Inventory Management API built with **FastAPI**, **SQLModel**, and **PostgreSQL** for managing electronic products and suppliers.

This project was developed as part of **Lab 6**, focusing on backend validation, error handling, inventory management, and supplier tracking.

---

## Features

* Product Management (CRUD)
* Supplier Management (CRUD)
* Product Validation
* Supplier Validation
* Bulk Product Price Updates
* Stock Adjustment
* Global Exception Handling
* Standardized Error Responses
* PostgreSQL Database Integration
* Interactive Swagger Documentation

---

## Technologies Used

* Python 3.14
* FastAPI
* SQLModel
* SQLAlchemy
* PostgreSQL
* Docker
* Uvicorn
* Pydantic v2

---

## Project Structure

```
TechVault-api/
│
├── database/
│   ├── __init__.py
│   └── session.py
│
├── exceptions/
│   └── handlers.py
│
├── models/
│   ├── __init__.py
│   ├── product.py
│   ├── supplier.py
│   └── stock_adjustment.py
│
├── .env
├── docker-compose.yml
├── main.py
├── requirements.txt
└── README.md
```

---

## Product Validation Rules

The API validates every product before it is saved.

### Product Name

* Must start with a capital letter
* Cannot contain special characters
* Must contain at least one word

### Brand

Allowed brands include:

* HP
* Dell
* Lenovo
* Apple
* Samsung
* Intel
* AMD
* Corsair
* Logitech
* Other

Brand names are automatically standardized.

### Category

Allowed categories are:

* Laptops
* Monitors
* Storage
* Processors
* Memory
* Keyboards
* Mice
* Accessories

### Price

* Minimum: KSh 100
* Maximum: KSh 500,000
* Maximum of two decimal places

### Stock

* Cannot be negative

### Warranty

* Between 0 and 36 months
* Products costing more than KSh 50,000 require a minimum 12-month warranty

### SKU

Format:

```
CAT-BRAND-0000
```

Example:

```
LAP-DEL-0001
```

---

## Supplier Validation

Each supplier includes:

* Name
* Contact Person
* Email
* Phone Number
* Active Status

Validation includes:

* Valid email format
* Valid Kenyan phone number
* Unique supplier name
* Unique supplier email

---

## API Endpoints

### Products

| Method | Endpoint           | Description      |
| ------ | ------------------ | ---------------- |
| POST   | `/products`        | Create Product   |
| GET    | `/products`        | Get All Products |
| GET    | `/products/{id}`   | Get Product      |
| PATCH  | `/products/{id}`   | Update Product   |
| DELETE | `/products/{id}`   | Delete Product   |
| GET    | `/products/search` | Search Products  |

### Suppliers

| Method | Endpoint          | Description       |
| ------ | ----------------- | ----------------- |
| POST   | `/suppliers`      | Create Supplier   |
| GET    | `/suppliers`      | Get All Suppliers |
| GET    | `/suppliers/{id}` | Get Supplier      |
| PATCH  | `/suppliers/{id}` | Update Supplier   |
| DELETE | `/suppliers/{id}` | Delete Supplier   |

### Inventory Operations

| Method | Endpoint                 | Description                |
| ------ | ------------------------ | -------------------------- |
| PATCH  | `/products/bulk-update`  | Apply Discount to Category |
| PATCH  | `/products/adjust-stock` | Increase Stock Quantities  |

---

## Standard Error Response

Every error returned by the API follows the same structure.

```json
{
    "success": false,
    "status_code": 422,
    "message": "Validation failed.",
    "errors": [],
    "timestamp": "2026-07-26T12:30:00",
    "path": "/products"
}
```

---

## Installation

### Clone the repository

```bash
git clone https://github.com/yourusername/TechVault-api.git

cd TechVault-api
```

---

### Create a Virtual Environment

Linux/macOS

```bash
python3 -m venv .venv

source .venv/bin/activate
```

Windows

```powershell
python -m venv .venv

.venv\Scripts\activate
```

---

### Start PostgreSQL

```bash
docker compose up -d
```

---

### Run the API

```bash
uvicorn main:app --reload
```

---

## Swagger Documentation

After starting the server, open:

Swagger UI

```
http://127.0.0.1:8000/docs
```

---

## Sample Product

```json
{
    "name": "Dell XPS 15 Laptop",
    "description": "Premium laptop with Intel Core i7 processor, 16GB RAM, 512GB SSD.",
    "brand": "Dell",
    "category": "Laptops",
    "price": 185000,
    "stock": 15,
    "warranty_months": 24,
    "sku": "LAP-DEL-0001",
    "supplier_id": 1
}
```

---

## Author

**Chris B. Ndei**

Backend Development Lab 6

TechVault Inventory API

