# Twiggy Genie – Architecture

## Overview
Twiggy Genie is a food ordering backend built with Python and FastAPI. It provides restaurant browsing, menu selection, cart management, order placement and a basic chat endpoint.

## Technologies
- Python
- FastAPI
- Uvicorn
- JSON data files
- Render for deployment

## Components
- API layer: Receives HTTP requests and returns JSON responses.
- Data layer: Stores restaurant, dish and intent information in JSON files.
- Cart and order logic: Handles selected items, cart totals and order placement.
- Chat logic: Processes food-related messages using basic intent logic.
- Delivery logic: Calculates distance and estimates delivery time.

## Request Flow
1. A client requests a restaurant list.
2. The client selects a restaurant and views its menu.
3. The client adds dishes to the cart.
4. The backend calculates the cart total.
5. The client places an order.
6. Delivery time is estimated using location data.

## API Endpoints
- GET /restaurants
- GET /menu/{restaurant_id}
- GET /cart
- POST /cart
- DELETE /cart
- POST /order
- POST /chat

## Deployment
The backend is deployed on Render using Uvicorn.
API documentation is available at /docs.

## Current Limitations
This is a backend prototype using JSON data. A full web chat interface, authenticated MCP integration and persistent per-user storage are not implemented yet.
