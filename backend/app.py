import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import json
from datetime import datetime
import re

# Internal Imports
from embeddings import build_index
from rag import retrieve_context, generate_answer
from utils import detect_language_style
from intent import detect_intent
from responses import ENGLISH_RESPONSES, ROMAN_NEPALI_RESPONSES

# Check if brick_calculator exists
try:
    from brick_calculator import calculate_bricks_required
    CALCULATOR_AVAILABLE = True
except ImportError:
    CALCULATOR_AVAILABLE = False
    print("⚠️ brick_calculator.py not found - calculation features disabled")

load_dotenv()

app = FastAPI(title="BrickShop Nepal Chatbot API")

# --- 1. CORS Setup (Essential for Frontend/Website testing) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows your HTML file to talk to this server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. Load Website Data ---
content_path = "data/website_content.txt" 
if not os.path.exists(content_path):
    content_path = "website_content.txt"

with open(content_path, "r", encoding="utf-8") as f:
    # Splitting by double newline to create distinct chunks for the AI
    texts = [t.strip() for t in f.read().split("\n\n") if t.strip()]

# --- 3. Build the FAISS Index ---
index = build_index(texts)

# --- 4. Session Management ---
user_sessions = {}

def get_session_id(request: Request):
    """Generate or retrieve session ID from request"""
    client_ip = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")
    return f"{client_ip}:{user_agent}"

def update_session_history(session_id, user_query, bot_response):
    """Store conversation history"""
    if session_id not in user_sessions:
        user_sessions[session_id] = {
            "history": [],
            "created_at": datetime.now().isoformat(),
            "last_active": datetime.now().isoformat()
        }
    
    user_sessions[session_id]["history"].append({
        "user": user_query,
        "bot": bot_response,
        "timestamp": datetime.now().isoformat()
    })
    
    # Keep only last 20 messages to prevent memory issues
    if len(user_sessions[session_id]["history"]) > 20:
        user_sessions[session_id]["history"] = user_sessions[session_id]["history"][-20:]
    
    user_sessions[session_id]["last_active"] = datetime.now().isoformat()

# --- 5. Request Model ---
class ChatRequest(BaseModel):
    message: str
    session_id: str = None
    user_info: dict = None

class CalculationRequest(BaseModel):
    length_ft: float
    height_ft: float
    thickness_inches: float = 4.5
    brick_type: str = "cm"

# --- 6. Helper Functions ---
def extract_dimensions_from_query(query):
    """Try to extract dimensions from natural language queries"""
    query_lower = query.lower()
    dimensions = {}
    
    # Look for patterns like "10x10", "10 by 10", "10 feet by 10 feet"
    # Pattern for "10x10" or "10x10 wall"
    pattern1 = r'(\d+\.?\d*)\s*[x×]\s*(\d+\.?\d*)'
    match1 = re.search(pattern1, query_lower)
    if match1:
        dimensions['length_ft'] = float(match1.group(1))
        dimensions['height_ft'] = float(match1.group(2))
    
    # Pattern for "10 by 10"
    pattern2 = r'(\d+\.?\d*)\s*by\s*(\d+\.?\d*)'
    match2 = re.search(pattern2, query_lower)
    if match2 and not dimensions:
        dimensions['length_ft'] = float(match2.group(1))
        dimensions['height_ft'] = float(match2.group(2))
    
    # Check for thickness mentions
    if '9"' in query or '9 inch' in query or '9in' in query:
        dimensions['thickness_inches'] = 9.0
    else:
        dimensions['thickness_inches'] = 4.5
    
    # Check for brick type
    if '101' in query or 'premium' in query:
        dimensions['brick_type'] = '101'
    else:
        dimensions['brick_type'] = 'cm'
    
    return dimensions

def generate_calculation_response(dimensions, style):
    """Generate calculation response based on dimensions"""
    if not dimensions.get('length_ft') or not dimensions.get('height_ft'):
        return None
    
    if not CALCULATOR_AVAILABLE:
        if style == "roman_nepali":
            return "Maf garnuhola, calculation service temporary unavailable. Phone garnuhos: 9824589706"
        else:
            return "Sorry, calculation service is temporarily unavailable. Please call: 9824589706"
    
    result = calculate_bricks_required(dimensions, dimensions.get('brick_type', 'cm'))
    
    if style == "roman_nepali":
        response = f"""📏 **CALCULATION RESULT:**

Wall Size: {dimensions['length_ft']} ft × {dimensions['height_ft']} ft
Wall Thickness: {dimensions['thickness_inches']}"
Brick Type: {'101 Premium' if dimensions.get('brick_type') == '101' else 'C.M. Standard'}

📊 **Result:**
• Total Area: {result['area_sqft']} sq ft
• Bricks Required: {result['bricks_needed']} ota (including 5% wastage)
• Trips Needed: {result['trips_needed']} trip ({result['trips_needed'] * 2000} ota)
• Estimated Cost: Rs. {result['estimated_cost']:,}

💡 **Tip:** Minimum 1 trip (2,000 ota) order garnu parcha."""
    else:
        response = f"""📏 **CALCULATION RESULT:**

Wall Size: {dimensions['length_ft']} ft × {dimensions['height_ft']} ft
Wall Thickness: {dimensions['thickness_inches']}"
Brick Type: {'101 Premium' if dimensions.get('brick_type') == '101' else 'C.M. Standard'}

📊 **Result:**
• Total Area: {result['area_sqft']} sq ft
• Bricks Required: {result['bricks_needed']} pieces (including 5% wastage)
• Trips Needed: {result['trips_needed']} trip ({result['trips_needed'] * 2000} pieces)
• Estimated Cost: Rs. {result['estimated_cost']:,}

💡 **Note:** Minimum order is 1 trip (2,000 pieces)."""
    
    return response

# --- 7. Main Chat Endpoint ---
@app.post("/chat")
async def chat(req: ChatRequest, request: Request):
    user_query = req.message.strip()
    session_id = req.session_id or get_session_id(request)
    
    # DEBUG: Print query info
    print(f"\n🔍 [DEBUG] Query: '{user_query}'")
    
    # Detect language style
    style = detect_language_style(user_query)
    print(f"🔍 [DEBUG] Language: {style}")
    
    # Detect intent
    intent = detect_intent(user_query)
    print(f"🔍 [DEBUG] Intent: {intent}")
    
    # Choose the correct response dictionary
    responses = ROMAN_NEPALI_RESPONSES if style == "roman_nepali" else ENGLISH_RESPONSES
    
    # Debug: Check if intent is in responses
    print(f"🔍 [DEBUG] Intent in responses: {intent in responses}")
    
    # --- SIMPLIFIED RESPONSE LOGIC ---
    
    # Check if query contains calculation request
    calculation_keywords = ["calculate", "kati chahiyo", "how many", "kati ota", "wall", "size", "dimension", "feet", "ft"]
    if any(keyword in user_query.lower() for keyword in calculation_keywords):
        # Try to extract dimensions
        dimensions = extract_dimensions_from_query(user_query)
        
        if dimensions.get('length_ft') and dimensions.get('height_ft'):
            # We have dimensions, generate calculation
            calculation_response = generate_calculation_response(dimensions, style)
            if calculation_response:
                update_session_history(session_id, user_query, calculation_response)
                return {
                    "reply": calculation_response,
                    "session_id": session_id,
                    "intent": "calculation",
                    "calculation_data": dimensions
                }
    
    # A. If intent exists in predefined responses, use it IMMEDIATELY
    if intent in responses:
        print(f"🔍 [DEBUG] Using predefined response for intent: {intent}")
        update_session_history(session_id, user_query, responses[intent])
        return {
            "reply": responses[intent],
            "session_id": session_id,
            "intent": intent,
            "style": style
        }
    
    # B. Check if user is asking about quantity less than minimum
    quantity_patterns = ["500", "1000", "1500", "1800", "1900"]
    if any(pattern in user_query for pattern in quantity_patterns) and any(word in user_query.lower() for word in ["brick", "itta", "ota", "pieces"]):
        if style == "roman_nepali":
            min_order_reply = """🚫 **MINIMUM ORDER:**\n\nHami minimum 1 trip (2,000 ota) ko matra order lindai chau.\n\n📞 Consultation: 9824589706"""
        else:
            min_order_reply = """🚫 **MINIMUM ORDER:**\n\nWe only accept minimum orders of 1 trip (2,000 pieces).\n\n📞 Consultation: 9824589706"""
        
        update_session_history(session_id, user_query, min_order_reply)
        return {
            "reply": min_order_reply,
            "session_id": session_id,
            "intent": "minimum_order",
            "style": style
        }
    
    # C. Default: Use RAG for complex questions
    print(f"🔍 [DEBUG] Using RAG for query")
    context = retrieve_context(user_query, texts, index)
    reply = generate_answer(user_query, context, style)
    
    # Add disclaimer for very short replies
    if len(reply.split()) < 10:
        if style == "roman_nepali":
            reply += "\n\nBistarai phone garnuhola: 9824589706"
        else:
            reply += "\n\nPlease call for details: 9824589706"
    
    update_session_history(session_id, user_query, reply)
    
    return {
        "reply": reply,
        "session_id": session_id,
        "intent": intent,
        "style": style
    }

# --- 8. Additional API Endpoints ---

@app.post("/calculate")
async def calculate_bricks(req: CalculationRequest, request: Request):
    """Direct calculation endpoint"""
    session_id = get_session_id(request)
    
    if not CALCULATOR_AVAILABLE:
        return {
            "error": "Calculator service not available",
            "message": "Please install brick_calculator.py module",
            "session_id": session_id
        }
    
    dimensions = {
        "length_ft": req.length_ft,
        "height_ft": req.height_ft,
        "thickness_inches": req.thickness_inches,
        "brick_type": req.brick_type
    }
    
    # Default to English style for API
    result = calculate_bricks_required(dimensions, req.brick_type)
    calculation_response = generate_calculation_response(dimensions, "english")
    
    update_session_history(session_id, f"Calculation: {dimensions}", calculation_response)
    
    return {
        "calculation": result,
        "message": calculation_response,
        "session_id": session_id
    }

@app.get("/session/{session_id}")
async def get_session_history(session_id: str):
    """Get conversation history for a session"""
    if session_id in user_sessions:
        return {
            "session_id": session_id,
            "history": user_sessions[session_id]["history"],
            "created_at": user_sessions[session_id]["created_at"],
            "last_active": user_sessions[session_id]["last_active"]
        }
    return {"error": "Session not found"}

@app.get("/stats")
async def get_chatbot_stats():
    """Get chatbot statistics"""
    total_sessions = len(user_sessions)
    total_messages = sum(len(session["history"]) for session in user_sessions.values())
    
    return {
        "total_sessions": total_sessions,
        "total_messages": total_messages,
        "active_sessions": len([s for s in user_sessions.values() 
                              if (datetime.now() - datetime.fromisoformat(s["last_active"])).seconds < 3600]),
        "server_time": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "BrickShop Chatbot API",
        "timestamp": datetime.now().isoformat(),
        "index_size": len(texts) if 'texts' in locals() else 0,
        "calculator_available": CALCULATOR_AVAILABLE
    }

# --- 9. Windows Execution & Protection ---
if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting BrickShop Chatbot Server...")
    print(f"📚 Loaded {len(texts)} text chunks from website content")
    print("🌐 Server running at: http://127.0.0.1:8000")
    print("📝 Chat endpoint: POST http://127.0.0.1:8000/chat")
    print("🩺 Health check: GET http://127.0.0.1:8000/health")
    print(f"🧮 Calculator: {'Available' if CALCULATOR_AVAILABLE else 'Not Available'}")
    print("\n📊 Available intents in responses:")
    print(f"English: {list(ENGLISH_RESPONSES.keys())}")
    print(f"Nepali: {list(ROMAN_NEPALI_RESPONSES.keys())}")
    
    # Workers=1 is important on Windows to prevent loading multiple AI models in RAM
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True, workers=1)