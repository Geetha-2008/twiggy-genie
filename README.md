# 🍔 Twiggy Genie – AI Food Ordering Assistant

Twiggy Genie is an AI-powered food ordering and recommendation assistant that helps users discover restaurants, explore menus, add dishes to their cart, and place food orders.

## 🚀 Features

- View available restaurants
- Explore restaurant menus
- Add food items to cart
- View cart and total price
- Place food orders
- Calculate delivery distance
- Estimate delivery time
- Food recommendation assistant

## 🛠️ Technologies Used

- Python
- FastAPI
- JSON
- REST API
- Uvicorn

## 📂 Project Structure

```text
twiggy-genie/
│
├── backend/
│   ├── data/
│   │   ├── restaurants.json
│   │   ├── dishes.json
│   │   └── intents.json
│   │
│   └── main.py
│
└── .gitignore
```

## ▶️ How to Run

1. Clone the repository.
2. Open the backend folder.
3. Create and activate a Python virtual environment.
4. Install the required dependencies.
5. Start the FastAPI server.

```bash
cd backend
pip install fastapi uvicorn
uvicorn main:app --reload
```

## 🔗 API Documentation

After starting the server, open:

```text
http://127.0.0.1:8000/docs
```

## 👩‍💻 Developer

Geetha-2008

GitHub: https://github.com/Geetha-2008

## 🎯 Project Goal

To make food ordering easier through an intelligent assistant with restaurant discovery, cart management, and delivery estimation.
