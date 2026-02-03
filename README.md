# Sales Backend API

A FastAPI backend with MySQL integration for CRUD operations. Simple, fast, and ready for frontend integration.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` with your MySQL credentials:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=sales_db
```

### 3. Setup MySQL Database

Choose one of these approaches:

#### Option A: Local MySQL
```bash
# Install MySQL locally, then create database
mysql -u root -p
CREATE DATABASE sales_db;
```

#### Option B: Docker MySQL (Easiest)
```bash
docker run --name mysql-sales \
  -e MYSQL_ROOT_PASSWORD=yourpassword \
  -e MYSQL_DATABASE=sales_db \
  -p 3306:3306 \
  -d mysql:8.0
```

#### Option C: Cloud MySQL
Use services like:
- **PlanetScale** (Free tier, no local setup)
- **Railway** (Easy deployment)
- **AWS RDS** (Production-ready)

### 4. Create Database Tables

The example models include `products` and `customers` tables. You can either:

**Option 1:** Let SQLAlchemy create tables automatically
- Uncomment line in `app/main.py`: `Base.metadata.create_all(bind=engine)`

**Option 2:** Use your existing tables
- Update `app/models.py` to match your existing database schema
- Skip table creation

### 5. Run the Application

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload

# Or using Python directly
python -m app.main
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📁 Project Structure

```
sales_backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── database.py          # Database connection & session
│   ├── models.py            # SQLAlchemy ORM models
│   ├── schemas.py           # Pydantic schemas
│   └── routers/
│       ├── __init__.py
│       ├── products.py      # Product CRUD endpoints
│       └── customers.py     # Customer CRUD endpoints
├── .env                     # Environment variables (create this)
├── .env.example            # Environment template
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🔌 API Endpoints

### Products
- `GET /api/products/` - Get all products
- `GET /api/products/{id}` - Get product by ID
- `POST /api/products/` - Create new product
- `PUT /api/products/{id}` - Update product
- `DELETE /api/products/{id}` - Delete product

### Customers
- `GET /api/customers/` - Get all customers
- `GET /api/customers/{id}` - Get customer by ID
- `POST /api/customers/` - Create new customer
- `PUT /api/customers/{id}` - Update customer
- `DELETE /api/customers/{id}` - Delete customer

### Health Check
- `GET /` - Root endpoint
- `GET /health` - Health check

## 🛠️ Connecting to Your Existing Database

1. **Update Models** (`app/models.py`):
   ```python
   class YourTable(Base):
       __tablename__ = "your_existing_table"
       
       id = Column(Integer, primary_key=True)
       # Add your columns matching the database schema
   ```

2. **Create Schemas** (`app/schemas.py`):
   ```python
   class YourTableCreate(BaseModel):
       # Define fields for creation
       pass
   ```

3. **Create Router** (`app/routers/your_table.py`):
   - Copy `products.py` as a template
   - Update model and schema references
   - Register in `main.py`

## 🌐 Frontend Integration

The API has CORS enabled for all origins. To connect from your frontend:

```javascript
// Example: Fetch all products
fetch('http://localhost:8000/api/products/')
  .then(response => response.json())
  .then(data => console.log(data));

// Example: Create a product
fetch('http://localhost:8000/api/products/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    name: 'Product Name',
    description: 'Description',
    price: 99.99,
    stock: 100
  })
})
  .then(response => response.json())
  .then(data => console.log(data));
```

## 📝 Example Requests

### Create a Product
```bash
curl -X POST "http://localhost:8000/api/products/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "description": "High-performance laptop",
    "price": 1299.99,
    "stock": 50
  }'
```

### Get All Products
```bash
curl "http://localhost:8000/api/products/"
```

### Update a Product
```bash
curl -X PUT "http://localhost:8000/api/products/1" \
  -H "Content-Type: application/json" \
  -d '{
    "price": 1199.99,
    "stock": 45
  }'
```

## 🔧 Tips & Best Practices

1. **Environment Variables**: Never commit `.env` file to version control
2. **Database Connection**: Use connection pooling (already configured)
3. **Error Handling**: All endpoints have proper error responses
4. **Validation**: Pydantic schemas validate all input data
5. **CORS**: Update `allow_origins` in production to your frontend URL
6. **Documentation**: Use `/docs` for interactive API testing

## 🐛 Troubleshooting

### Can't connect to MySQL
- Check MySQL is running: `mysql -u root -p`
- Verify credentials in `.env` file
- Check firewall/port 3306 is open

### Import errors
- Ensure you're in the project directory
- Activate virtual environment if using one
- Reinstall dependencies: `pip install -r requirements.txt`

### Table doesn't exist
- Uncomment `Base.metadata.create_all(bind=engine)` in `main.py`
- Or create tables manually in MySQL

## 📚 Learn More

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

---

**Ready to build!** 🎉 Start the server and visit http://localhost:8000/docs to explore your API.
