# Application Architecture Diagram

```mermaid
graph TB
    Client[Client Applications] --> Gateway[API Gateway]
    
    subgraph FastAPI Application
        Gateway --> Products[Products API]
        Gateway --> Orders[Orders API]
        Gateway --> Webhooks[Webhook API]
        
        Products --> ProductService[Product Service]
        Orders --> OrderService[Order Service]
        Webhooks --> OrderService
        
        ProductService --> ProductRepo[Product Repository]
        OrderService --> OrderRepo[Order Repository]
        OrderService --> ProductService
        
        ProductRepo --> Storage[(In-Memory Storage)]
        OrderRepo --> Storage
    end
    
    PaymentGateway[Payment Gateway] --> Webhooks
```

## Component Description

1. **API Gateway**
   - Entry point for all client requests
   - Route management
   - Request/Response handling

2. **API Layer**
   - Products API: Handles product CRUD operations
   - Orders API: Manages order creation and updates
   - Webhook API: Processes payment notifications

3. **Service Layer**
   - Product Service: Business logic for products
   - Order Service: Business logic for orders
   - Integration between services

4. **Repository Layer**
   - In-memory storage implementation
   - CRUD operations
   - Data persistence (temporary)

5. **External Systems**
   - Payment Gateway: Sends payment confirmations
   - Client Applications: Consume the API

## Data Flow Description

1. **Creating a Product:**
```mermaid
sequenceDiagram
    Client->>API Gateway: POST /products
    API Gateway->>Products API: Forward request
    Products API->>Product Service: Create product
    Product Service->>Product Repository: Store product
    Product Repository-->>Product Service: Return product
    Product Service-->>Products API: Return response
    Products API-->>Client: 201 Created
```

2. **Creating an Order:**
```mermaid
sequenceDiagram
    Client->>API Gateway: POST /orders
    API Gateway->>Orders API: Forward request
    Orders API->>Order Service: Create order
    Order Service->>Product Service: Check product
    Product Service->>Product Repository: Get product
    Product Repository-->>Product Service: Return product
    Product Service-->>Order Service: Return product
    Order Service->>Order Repository: Store order
    Order Repository-->>Order Service: Return order
    Order Service-->>Orders API: Return response
    Orders API-->>Client: 201 Created
```

3. **Payment Webhook Flow:**
```mermaid
sequenceDiagram
    Payment Gateway->>Webhook API: POST /webhooks/payment
    Webhook API->>Order Service: Update order
    Order Service->>Order Repository: Update status
    Order Repository-->>Order Service: Return updated order
    Order Service-->>Webhook API: Return response
    Webhook API-->>Payment Gateway: 200 OK
```
