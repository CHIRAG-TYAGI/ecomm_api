# E-Commerce Microservices API (FastAPI)

[![CI](https://github.com/CHIRAG-TYAGI/ecomm_api/actions/workflows/ci.yml/badge.svg)](https://github.com/CHIRAG-TYAGI/ecomm_api/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

A modular, microservices-oriented e-commerce backend built with **FastAPI**, covering product inventory management, order processing, payment webhook integration, and automated API testing.

## Architecture & Documentation
- System architecture blueprint: [`ArchitectureDiagram.pdf`](./ArchitectureDiagram.pdf) & [`architecture.puml`](./architecture.puml)
- Extended engineering docs: [`DOCUMENTATION.md`](./DOCUMENTATION.md)
- Design notes: [`microservices_design.ipynb`](./microservices_design.ipynb)

## Core Capabilities
- **Product Catalog Service:** Create, query, and manage SKU pricing & stock levels (`POST /products`)
- **Order Processing:** Validated order creation and inventory-linked state updates (`POST /orders`)
- **Payment Webhooks:** Webhook handler integration for asynchronous payment confirmation
- **Interactive API Docs:** Built-in Swagger UI (`/docs`) and ReDoc (`/redoc`)

## Deployment on Render

### Prerequisites
- A [Render](https://render.com) account
- Your code pushed to GitHub

### Deployment Steps

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click "New +" and select "Web Service"
3. Connect your GitHub repository
4. Configure the service with:
   - Name: `ecomm-api` (or your preferred name)
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn src.main:app --host 0.0.0.0 --port $PORT`
   - Plan: Choose your preferred plan (Free tier is available)

After deployment, your API will be accessible at the URL provided by Render (typically `https://your-app-name.onrender.com`).

### Key Differences from Local Setup
- Uses `0.0.0.0` instead of `127.0.0.1` to allow external connections
- Uses `$PORT` environment variable provided by Render
- Production mode (no auto-reload)
- Automatic HTTPS/SSL provided by Render

## Getting Started

### Prerequisites
- Python 3.9 or higher
- Git

### Installation

1. Clone the repository
```bash
git clone https://github.com/CHIRAG-TYAGI/ecomm_api.git
cd ecomm_api
```

2. Create and activate virtual environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/macOS
python -m venv .venv
source .venv/bin/activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

## Running the Application

1. Start the FastAPI server
```bash
# From the project root
python run.py
```
The server will start at `http://127.0.0.1:8000`

2. Access the API documentation:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Testing the API

### Running Tests
```bash
# Run all tests
pytest src/tests -v

# Run specific test file
pytest src/tests/test_products.py -v
pytest src/tests/test_orders.py -v
```

### Manual Testing with Swagger UI

1. **Create a Product**
   - Go to http://127.0.0.1:8000/docs
   - Expand POST /products endpoint
   - Click "Try it out"
   - Use this sample JSON:
   ```json
   {
     "sku": "PROD001",
     "name": "Gaming Laptop",
     "price": 999.99,
     "stock": 50
   }
   ```
   - Click "Execute"

2. **Create an Order**
   - Expand POST /orders endpoint
   - Click "Try it out"
   - Use this sample JSON (replace product_id with actual ID):
   ```json
   {
     "product_id": "your-product-id",
     "quantity": 2
   }
   ```
   - Click "Execute"

3. **Test Payment Webhook**
   - Expand POST /webhooks/payment endpoint
   - Click "Try it out"
   - Use this sample JSON (replace order_id with actual ID):
   ```json
   {
     "order_id": "your-order-id",
     "status": "succeeded"
   }
   ```
   - Add required headers:
     - X-Webhook-Signature: (generated signature)
     - X-Event-Id: (unique event ID)
   - Click "Execute"

## Project Structure
```
src/
├── api/                # API routes
│   ├── products.py     # Product endpoints
│   └── orders.py       # Order endpoints
├── models/             # Data models
│   ├── product.py      # Product schemas
│   └── order.py       # Order schemas
├── repositories/       # Data storage
│   └── base.py        # Generic repository
├── services/          # Business logic
│   ├── product.py     # Product service
│   └── order.py      # Order service
└── tests/            # Test files
    ├── test_products.py
    └── test_orders.py
```

## Testing Script

A test script is provided to test all endpoints in sequence:

```bash
python test_api.py
```

This will:
1. Create a test product
2. List all products
3. Update product stock
4. Create an order
5. Update order status
6. Test payment webhook

## API Endpoints

### Products API
- `GET /products` - List all products
- `POST /products` - Create a product
- `GET /products/{product_id}` - Get product details
- `PUT /products/{product_id}` - Update product

### Orders API
- `POST /orders` - Create an order
- `GET /orders/{order_id}` - Get order details
- `PUT /orders/{order_id}` - Update order status

### Webhooks
- `POST /webhooks/payment` - Payment webhook endpoint

## Development

### Running in Development Mode
The server automatically reloads when code changes are detected:
```bash
uvicorn src.main:app --reload
```

### Code Style
The project follows PEP 8 guidelines. To check code style:
```bash
# Install flake8
pip install flake8

# Run flake8
flake8 src/
```

## Documentation

- Architecture diagrams are in `architecture_diagram.md`
- Complete learning guide in `LEARNING_GUIDE.md`
- API documentation available at `/docs` endpoint

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details

## Acknowledgments

- FastAPI documentation and community
- Python community for excellent packages
- All contributors and users
