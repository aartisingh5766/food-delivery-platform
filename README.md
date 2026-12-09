<h1 align="center">🍔 FoodHub — Food Delivery Platform</h1>

<p align="center">
  A full-stack food ordering platform with a <b>React</b> frontend, a <b>FastAPI</b> REST backend and <b>MongoDB</b>,
  featuring JWT authentication, a server-side cart, checkout and <b>real-time order tracking over WebSockets</b>.
</p>

<p align="center">
  <img alt="React" src="https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white">
  <img alt="Vite" src="https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white">
  <img alt="MongoDB" src="https://img.shields.io/badge/MongoDB-Motor-47A248?logo=mongodb&logoColor=white">
  <img alt="JWT" src="https://img.shields.io/badge/Auth-JWT-000000?logo=jsonwebtokens&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white">
</p>

<p align="center">
  <img src="docs/screenshots/home.png" alt="FoodHub home page" width="900">
</p>

---

## 📑 Table of contents

- [Features](#-features)
- [Screenshots](#-screenshots)
- [Tech stack](#-tech-stack)
- [Architecture](#-architecture)
- [Getting started](#-getting-started)
- [API reference](#-api-reference)
- [Data model & indexes](#-data-model--indexes)
- [Order lifecycle](#-order-lifecycle)
- [Project structure](#-project-structure)

## ✨ Features

**Customer**
- Browse restaurants with search (MongoDB text index), cuisine filters and sorting by rating, delivery time or cost
- Restaurant menus grouped by category, with a veg-only filter and live availability
- Server-side cart (one restaurant at a time), quantity controls, and an itemised bill with tax and a free-delivery threshold
- Checkout with address, phone, payment method (COD / UPI / card) and notes
- Order history and a **live order tracker** that updates instantly when the restaurant changes the status

**Admin**
- Order dashboard with revenue and order stats, status filters and a **live feed** of new orders
- Status transitions enforced on the server (`placed → confirmed → preparing → out_for_delivery → delivered`, or `cancelled`)
- Full CRUD for restaurants and menu items, open/closed and item availability toggles

**Platform**
- RESTful API for users, restaurants, menus, cart and orders
- Token-based authentication (JWT + bcrypt) with **role-based protected routes** on the API and in the React router
- Pydantic v2 models for request validation and typed responses
- Interactive API testing with FastAPI's auto-generated **Swagger UI** (`/docs`), including an *Authorize* login button
- Prices are re-read from the menu at checkout, so the client cannot tamper with totals
- Optimistic concurrency guard on status updates to avoid lost updates

## 📸 Screenshots

| Restaurant menu & cart | Cart & bill |
|---|---|
| <img src="docs/screenshots/restaurant-menu.png" alt="Restaurant menu"> | <img src="docs/screenshots/cart.png" alt="Cart"> |
| **Live order tracking** | **Admin order dashboard** |
| <img src="docs/screenshots/order-tracking.png" alt="Order tracking"> | <img src="docs/screenshots/admin-orders.png" alt="Admin orders"> |
| **Admin restaurant & menu management** | **Swagger API docs** |
| <img src="docs/screenshots/admin-restaurants.png" alt="Admin restaurants"> | <img src="docs/screenshots/swagger-docs.png" alt="Swagger docs"> |

## 🛠 Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, React Router 6, Context API, Vite, plain CSS |
| Backend | FastAPI, Pydantic v2, Uvicorn, WebSockets |
| Database | MongoDB with the async Motor driver |
| Auth | JWT (PyJWT), bcrypt password hashing, OAuth2 password flow |
| DevOps | Docker multi-stage build, Docker Compose |

## 🏗 Architecture

```mermaid
flowchart LR
    subgraph Browser
        UI[React SPA<br/>AuthContext · CartContext]
    end
    subgraph Backend[FastAPI]
        R[REST routers<br/>auth · restaurants · menu · cart · orders]
        WS[WebSocket hub<br/>/api/ws/orders/:id · /api/ws/admin]
        D[Auth dependencies<br/>get_current_user · require_admin]
    end
    DB[(MongoDB)]

    UI -- "HTTPS + Bearer JWT" --> R
    UI <-- "live status events" --> WS
    R --> D
    R -- Motor --> DB
    R -- "broadcast on status change" --> WS
```

1. The React app stores the JWT after login and sends it as a `Bearer` token on every request.
2. FastAPI dependencies decode the token, load the user and enforce the role (`customer` / `admin`).
3. When an admin changes an order's status, the API saves it to MongoDB and broadcasts the updated order to that order's WebSocket channel and to the admin feed.
4. The customer's order page and the admin dashboard receive the event and re-render immediately (with automatic reconnect).

## 🚀 Getting started

### Option A — Docker (one command)

Requires only [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
git clone https://github.com/aartisingh5766/food-delivery-platform.git
cd food-delivery-platform
docker compose up --build
```

Open **http://localhost:8000** — the app, the API and Swagger docs (`/docs`) are all served from that one port.
The first build takes a few minutes; later starts take seconds. Stop with `Ctrl+C`, or run `docker compose down` (add `-v` to also wipe the database).

What runs:

| Container | Image | Purpose |
|---|---|---|
| `mongo` | `mongo:7` | Database, data kept in the `mongo-data` volume, health-checked |
| `app` | built from the multi-stage `Dockerfile` | Stage 1 builds the React app with Node; stage 2 runs FastAPI on Python 3.12 as a non-root user and serves both the API and the built frontend |

The app starts only after MongoDB reports healthy. Use `APP_PORT=9000 docker compose up` if port 8000 is busy.

### Option B — Run without Docker

#### Prerequisites

- Python 3.10+
- Node.js 18+
- MongoDB on `mongodb://localhost:27017` (or a MongoDB Atlas connection string)

#### 1. Clone

```bash
git clone https://github.com/aartisingh5766/food-delivery-platform.git
cd food-delivery-platform
```

#### 2. Backend (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                # set JWT_SECRET to a long random string
uvicorn app.main:app --reload --port 8000
```

On first start the API creates the MongoDB indexes and seeds demo restaurants, menus and users.
Swagger UI: **http://localhost:8000/docs**

#### 3. Frontend (React)

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**. The Vite dev server proxies `/api` (including WebSockets) to the backend.

### Demo accounts

| Role | Email | Password |
|---|---|---|
| Customer | `demo@foodhub.dev` | `demo123` |
| Admin | `admin@foodhub.dev` | `admin123` |

> These are seeded for local development only. Change `ADMIN_PASSWORD` and `JWT_SECRET` before deploying.

**Try the real-time flow:** log in as the customer in one window and place an order. Log in as the admin in a private window and move the order through its statuses — the customer's tracker updates instantly.

### Environment variables (`backend/.env`)

| Variable | Default | Description |
|---|---|---|
| `MONGO_URL` | `mongodb://localhost:27017` | MongoDB connection string |
| `DB_NAME` | `food_delivery` | Database name |
| `JWT_SECRET` | `dev-secret-change-me` | Secret used to sign JWTs |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token lifetime |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Allowed frontend origins |
| `SEED_DATA` | `true` | Seed demo data on start-up |
| `ADMIN_EMAIL` / `ADMIN_PASSWORD` | `admin@foodhub.dev` / `admin123` | Seeded admin account |
| `FRONTEND_DIST` | `frontend/dist` | Built React app that FastAPI serves (used by Docker) |

## 📚 API reference

Full interactive documentation is available at `/docs` (Swagger UI) and `/redoc`.

| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/api/auth/register` | Public | Create a customer account, returns a JWT |
| `POST` | `/api/auth/login` | Public | JSON login, returns a JWT |
| `POST` | `/api/auth/token` | Public | OAuth2 form login (Swagger *Authorize*) |
| `GET` | `/api/auth/me` | User | Current user profile |
| `GET` | `/api/restaurants` | Public | List / search (`q`, `city`, `cuisine`, `sort`, `open_only`, `skip`, `limit`) |
| `GET` | `/api/restaurants/cuisines` | Public | Distinct cuisines |
| `GET` | `/api/restaurants/{id}` | Public | Restaurant details |
| `POST` `PATCH` `DELETE` | `/api/restaurants[/{id}]` | Admin | Manage restaurants |
| `GET` | `/api/restaurants/{id}/menu` | Public | Menu items |
| `POST` | `/api/restaurants/{id}/menu` | Admin | Add a menu item |
| `PATCH` `DELETE` | `/api/menu/{item_id}` | Admin | Update / delete a menu item |
| `GET` `DELETE` | `/api/cart` | Customer | View / clear cart |
| `POST` | `/api/cart/items?replace=` | Customer | Add item (`409` if the cart holds another restaurant's items) |
| `PATCH` `DELETE` | `/api/cart/items/{menu_item_id}` | Customer | Change quantity / remove item |
| `POST` | `/api/orders` | Customer | Checkout from the cart |
| `GET` | `/api/orders` | Customer | My orders, newest first |
| `GET` | `/api/orders/{id}` | Owner / Admin | Order details |
| `POST` | `/api/orders/{id}/cancel` | Owner | Cancel while still `placed` |
| `PATCH` | `/api/orders/{id}/status` | Admin | Advance status (validated transitions) |
| `GET` | `/api/admin/orders?status=` | Admin | All orders, optional status filter |
| `GET` | `/api/admin/stats` | Admin | Order counts and revenue by status |
| `WS` | `/api/ws/orders/{id}?token=` | Owner / Admin | Live updates for one order |
| `WS` | `/api/ws/admin?token=` | Admin | Live feed of all order events |

<details>
<summary><b>Example: register, add to cart and check out with curl</b></summary>

```bash
# Register and capture the token
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Asha","email":"asha@example.com","password":"secret123"}' | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# Add a menu item to the cart
curl -X POST http://localhost:8000/api/cart/items \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"menu_item_id":"<MENU_ITEM_ID>","quantity":2}'

# Place the order
curl -X POST http://localhost:8000/api/orders \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"delivery_address":"12 MG Road, Bengaluru","phone":"9876543210","payment_method":"cod"}'
```
</details>

## 🗄 Data model & indexes

| Collection | Key fields | Indexes (and the query they serve) |
|---|---|---|
| `users` | `name, email, phone, password_hash, role, created_at` | `email` **unique** — login and duplicate check |
| `restaurants` | `name, description, cuisines[], address, city, image, rating, delivery_time_min, cost_for_two, is_open` | text index on `name, cuisines, description` — search; `{city, rating}` — city listing by rating; `cuisines` — cuisine filter |
| `menu_items` | `restaurant_id, name, description, price, category, is_veg, is_available, image` | `{restaurant_id, category}` — load a menu grouped by category |
| `carts` | `user_id, restaurant_id, items[{menu_item_id, quantity}], updated_at` | `user_id` **unique** — one cart per user |
| `orders` | `user_id, restaurant_id, items[], subtotal, delivery_fee, tax, total, status, status_history[], delivery_address, phone, payment_method, created_at` | `{user_id, created_at}` — "my orders"; `{status, created_at}` — admin queue by status |

**Pricing:** 5% tax; ₹40 delivery fee, free for orders above ₹500.

## 🔄 Order lifecycle

```mermaid
stateDiagram-v2
    [*] --> placed: customer checks out
    placed --> confirmed: admin
    placed --> cancelled: customer or admin
    confirmed --> preparing: admin
    confirmed --> cancelled: admin
    preparing --> out_for_delivery: admin
    out_for_delivery --> delivered: admin
    delivered --> [*]
    cancelled --> [*]
```

Every transition is appended to `status_history` with a timestamp and pushed to connected clients over WebSockets.

## 📁 Project structure

```
food-delivery-platform/
├── backend/
│   ├── app/
│   │   ├── main.py            # App factory, CORS, lifespan (DB connect + seed), router wiring
│   │   ├── config.py          # Settings loaded from environment / .env
│   │   ├── database.py        # Motor client and index creation
│   │   ├── schemas.py         # Pydantic request/response models
│   │   ├── security.py        # bcrypt hashing and JWT encode/decode
│   │   ├── deps.py            # get_current_user / require_admin dependencies
│   │   ├── realtime.py        # WebSocket connection manager (pub/sub channels)
│   │   ├── seed.py            # Demo users, restaurants and menus
│   │   ├── utils.py           # ObjectId helpers and serialisation
│   │   └── routers/
│   │       ├── auth.py        # register, login, token, me
│   │       ├── restaurants.py # list/search, CRUD
│   │       ├── menu.py        # menu items CRUD
│   │       ├── cart.py        # server-side cart and bill calculation
│   │       └── orders.py      # checkout, history, admin status, WebSockets
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api.js             # fetch wrapper with JWT + error handling
│   │   ├── context/           # AuthContext, CartContext
│   │   ├── hooks/             # useLiveSocket (auto-reconnecting WebSocket)
│   │   ├── components/        # Navbar, ProtectedRoute, StatusTracker
│   │   ├── pages/             # Home, Restaurant, Cart, Checkout, Orders, OrderDetail, Login, Register
│   │   │   └── admin/         # AdminOrders, AdminRestaurants
│   │   └── styles.css
│   ├── index.html
│   └── vite.config.js         # Dev proxy for /api and WebSockets
├── docs/screenshots/
├── Dockerfile                 # Multi-stage: Node build -> Python runtime (non-root)
└── docker-compose.yml         # mongo + app, health checks, persistent volume
```

## 📦 Production build

The Docker image is the production build: FastAPI serves the API, WebSockets and the built React app from one origin
(no CORS or proxy needed, and client-side routes such as `/orders/123` fall back to `index.html`).

Without Docker: run `npm run build` in `frontend/`, then start the backend — it automatically serves `frontend/dist` if it exists.
Alternatively serve `frontend/dist` from any static host and set `VITE_API_URL` at build time to point at the deployed API.
Run the API with `uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1` (the WebSocket hub is in-memory, so use a single worker or add a shared broker such as Redis pub/sub to scale out).

## 👩‍💻 Author

**Aarti Singh** — [@aartisingh5766](https://github.com/aartisingh5766)
