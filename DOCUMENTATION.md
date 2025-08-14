# Microservices E-Commerce API Documentation

## Architecture Overview

```mermaid
graph TB
    Client[Client Applications] --> API[FastAPI Application]
    API --> Products[Products Service]
    API --> Orders[Orders Service]
    Products --> ProductRepo[Product Repository]
    Orders --> OrderRepo[Order Repository]
    Orders -.-> Products
    WebhookService[Payment Webhook Service] --> Orders
    
    subgraph Services Layer
        Products
        Orders
    end
    
    subgraph Data Layer
        ProductRepo
        OrderRepo
    end
```

## Directory Structure

```
src/
├── api/
│   ├── __init__.py
│   ├── products.py      # Product endpoints
│   └── orders.py        # Order endpoints
├── models/
│   ├── __init__.py
│   ├── product.py       # Product data models
│   └── order.py         # Order data models
├── repositories/
│   ├── __init__.py
│   └── base.py          # Generic repository implementation
├── services/
│   ├── __init__.py
│   ├── product.py       # Product business logic
│   └── order.py         # Order business logic
├── tests/
│   ├── __init__.py
│   ├── test_products.py # Product endpoint tests
│   └── test_orders.py   # Order endpoint tests
└── main.py             # Application entry point
```

## Component Details

### 1. Entry Points

#### `main.py`
- Main application configuration
- FastAPI app instance creation
- Router registration
- Dependency injection setup
- CORS middleware configuration
- Exception handlers

#### `run.py`
- Server startup script
- Uvicorn configuration
- Development server settings

### 2. API Layer (`src/api/`)

#### `products.py`
- Product-related endpoints:
  - GET /products - List all products
  - GET /products/{id} - Get single product
  - POST /products - Create product
  - PUT /products/{id} - Update product

#### `orders.py`
- Order-related endpoints:
  - POST /orders - Create order
  - GET /orders/{id} - Get order details
  - PUT /orders/{id} - Update order status
  - POST /webhooks/payment - Payment webhook endpoint

### 3. Models Layer (`src/models/`)

#### `product.py`
- Product Pydantic models:
  - ProductCreate
  - ProductUpdate
  - ProductInDB
- Validation rules for:
  - SKU format
  - Price range
  - Stock quantity

#### `order.py`
- Order Pydantic models:
  - OrderCreate
  - OrderUpdate
  - OrderInDB
- Order status enumeration
- Validation rules for:
  - Quantity limits
  - Status transitions

### 4. Repository Layer (`src/repositories/`)

#### `base.py`
- Generic in-memory repository implementation
- CRUD operations:
  - create
  - get
  - update
  - delete
  - list
- Index management for efficient queries

### 5. Services Layer (`src/services/`)

#### `product.py`
- Product business logic
- Stock management
- Product validation
- Product search functionality

#### `order.py`
- Order processing logic
- Status management
- Integration with product service
- Payment webhook handling

### 6. Tests (`src/tests/`)

#### `test_products.py`
- Product endpoint integration tests
- Repository tests
- Service layer tests

#### `test_orders.py`
- Order endpoint integration tests
- Repository tests
- Service layer tests
- Webhook tests

## Data Flow Examples

### 1. Creating a Product

```mermaid
sequenceDiagram
    Client->>API: POST /products
    API->>ProductService: create_product()
    ProductService->>ProductRepo: create()
    ProductRepo-->>ProductService: product
    ProductService-->>API: product
    API-->>Client: 201 Created
```

### 2. Creating an Order

```mermaid
sequenceDiagram
    Client->>API: POST /orders
    API->>OrderService: create_order()
    OrderService->>ProductService: get_product()
    ProductService-->>OrderService: product
    OrderService->>ProductService: update_stock()
    OrderService->>OrderRepo: create()
    OrderRepo-->>OrderService: order
    OrderService-->>API: order
    API-->>Client: 201 Created
```

## API Endpoints

### Products API

1. **List Products**
   - Endpoint: `GET /products`
   - Query Parameters:
     - skip: int (pagination)
     - limit: int (pagination)
     - name: str (optional search)

2. **Create Product**
   - Endpoint: `POST /products`
   - Request Body:
     ```json
     {
       "sku": "string",
       "name": "string",
       "price": float,
       "stock": int
     }
     ```

3. **Get Product**
   - Endpoint: `GET /products/{product_id}`

4. **Update Product**
   - Endpoint: `PUT /products/{product_id}`
   - Request Body: Same as Create Product

### Orders API

1. **Create Order**
   - Endpoint: `POST /orders`
   - Request Body:
     ```json
     {
       "product_id": "string",
       "quantity": int
     }
     ```

2. **Get Order**
   - Endpoint: `GET /orders/{order_id}`

3. **Update Order Status**
   - Endpoint: `PUT /orders/{order_id}`
   - Request Body:
     ```json
     {
       "status": "string" // PENDING, PAID, CANCELLED, COMPLETED
     }
     ```

4. **Payment Webhook**
   - Endpoint: `POST /webhooks/payment`
   - Headers:
     - X-Webhook-Signature
     - X-Event-Id
   - Request Body:
     ```json
     {
       "order_id": "string",
       "status": "string"
     }
     ```

## Security Measures

1. Input Validation
   - Pydantic models
   - Type checking
   - Range validation

2. Webhook Security
   - HMAC signature verification
   - Event ID deduplication

## Testing

1. Run Tests:
   ```bash
   pytest src/tests -v
   ```

2. Test Coverage:
   - API endpoints
   - Business logic
   - Data validation
   - Error handling
   - Webhook processing

## Deployment

1. Development:
   ```bash
   python run.py
   ```

2. Production Considerations:
   - Use production ASGI server
   - Configure CORS appropriately
   - Set up proper logging
   - Use environment variables
   - Implement rate limiting
   - Add authentication/authorization

## Future Improvements

1. Persistence Layer
   - Replace in-memory storage with database
   - Add transaction support
   - Implement data migration

2. Authentication
   - Add JWT authentication
   - Role-based access control
   - API key management

3. Monitoring
   - Add metrics collection
   - Implement logging
   - Set up health checks

4. Caching
   - Add Redis cache
   - Implement cache invalidation
   - Cache frequently accessed data

5. Documentation
   - Add API versioning
   - Implement API changelog
   - Add request/response examples
