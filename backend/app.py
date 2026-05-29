# backend/app.py
"""Flask API for Coffee Rating Application using MongoDB.

Provides two endpoints:
- GET /api/coffees : list all coffee entries.
- POST /api/coffees/<int:coffee_id>/vote : increment vote count.

The database is seeded with sample coffees on first run.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from database import get_collection
from pymongo import ReturnDocument

app = Flask(__name__)
# Enable CORS for all origins; adjust in production if needed.
CORS(app)

def serialize_coffee(doc):
    """Convert a MongoDB document to JSON‑serializable dict."""
    return {
        "id": str(doc.get("_id")),
        "name": doc.get("name"),
        "description": doc.get("description"),
        "image_url": doc.get("image_url"),
        "votes": doc.get("votes", 0),
    }

@app.route('/api/coffees', methods=['GET'])
def get_coffees():
    """Return a JSON list of all coffees from MongoDB."""
    try:
        collection = get_collection()
        coffees = [serialize_coffee(doc) for doc in collection.find()]
        return jsonify(coffees), 200
    except Exception as e:
        return jsonify({"error": "Failed to fetch coffees.", "details": str(e)}), 500


@app.route('/api/coffees/<coffee_id>/vote', methods=['POST'])
def vote_coffee(coffee_id):
    """Increment vote count for a coffee identified by coffee_id (ObjectId string)."""
    try:
        collection = get_collection()
        # Convert string to ObjectId; handle invalid format.
        from bson.objectid import ObjectId as BsonObjectId
        obj_id = BsonObjectId(coffee_id)
        result = collection.find_one_and_update(
            {"_id": obj_id},
            {"$inc": {"votes": 1}},
            return_document=ReturnDocument.AFTER,
        )
        if result is None:
            return jsonify({"error": f"Coffee with id {coffee_id} not found."}), 404
        return jsonify({"message": "Vote added successfully", "votes": result.get("votes", 0)}), 200
    except Exception as e:
        return jsonify({"error": "Failed to register vote.", "details": str(e)}), 500

def init_db():
    """Clear the coffees collection and seed with sample data on each startup."""
    collection = get_collection()
    # Remove any existing documents to ensure a fresh start
    collection.delete_many({})
    sample_coffees = [
        {"name": "Ethiopian Yirgacheffe", "description": "Bright and floral coffee with citrus and tea-like notes.", "image_url": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085", "votes": 125},
        {"name": "Sumatra Mandheling", "description": "Full-bodied coffee with earthy and chocolate flavors.", "image_url": "https://images.unsplash.com/photo-1509042239860-f550ce710b93", "votes": 150},
        {"name": "Cold Brew Nitro", "description": "Smooth cold brew infused with nitrogen for a creamy texture.", "image_url": "https://images.unsplash.com/photo-1517701604599-bb29b565090c", "votes": 120},
        {"name": "Vanilla Latte", "description": "Espresso combined with steamed milk and vanilla syrup.", "image_url": "https://images.unsplash.com/photo-1572442388796-11668a67e53d", "votes": 125},
        {"name": "Mexican Chiapas", "description": "Nutty and chocolatey coffee with mild acidity.", "image_url": "https://images.unsplash.com/photo-1447933601403-0c6688de566e", "votes": 120},
        {"name": "Cappuccino", "description": "Classic Italian coffee topped with rich milk foam.", "image_url": "https://images.unsplash.com/photo-1534778101976-62847782c213", "votes": 98},
        {"name": "Caramel Macchiato", "description": "Espresso layered with milk and caramel drizzle.", "image_url": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735", "votes": 87},
        {"name": "Mocha", "description": "Espresso blended with chocolate and steamed milk.", "image_url": "https://images.unsplash.com/photo-1521302080371-df1d4c0e7b1c", "votes": 110},
        {"name": "Flat White", "description": "Velvety espresso drink with microfoam milk.", "image_url": "https://images.unsplash.com/photo-1497636577773-f1231844b336", "votes": 76},
        {"name": "Americano", "description": "Espresso diluted with hot water for a smooth taste.", "image_url": "https://images.unsplash.com/photo-1509785307050-d4066910ec1e", "votes": 92},
    ]
    collection.insert_many(sample_coffees)
    print("Database seeded with sample coffees.")
# Initialize DB on startup
init_db()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
