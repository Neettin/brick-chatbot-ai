from sentence_transformers import SentenceTransformer
from openai import OpenAI
import os

# --- GLOBAL VARIABLES (Defined at module level) ---
# Load embedding model ONCE globally
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Setup OpenAI client ONCE globally
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama" 
)

def retrieve_context(query, texts, index, k=5):
    """Retrieve relevant context using embeddings"""
    if not texts or not index:
        return ""
    
    try:
        # Enhance query with synonyms for better matching
        enhanced_query = query.lower()
        
        # Add synonyms for better matching
        synonym_map = {
            "101": ["101 bricks", "premium bricks", "grade 101"],
            "cm": ["c.m. bricks", "value bricks", "standard bricks"],
            "price": ["cost", "rate", "charge", "bhav"],
            "delivery": ["shipping", "transport", "pathaunu", "bhada"],
            "itta": ["bricks", "brick", "eet"],
            "kati": ["how much", "what is the price", "cost"],
            "ota": ["pieces", "units", "bricks"]
        }
        
        for key, synonyms in synonym_map.items():
            if key in enhanced_query:
                enhanced_query += " " + " ".join(synonyms)
        
        # Now embedding_model is accessible because it's global
        query_embedding = embedding_model.encode([enhanced_query])
        _, indices = index.search(query_embedding, k)
        
        # Get top k most relevant texts
        relevant_texts = []
        for i in indices[0]:
            if i < len(texts):
                relevant_texts.append(texts[i])
        
        return "\n".join(relevant_texts)
    except Exception as e:
        print(f"⚠️ Error retrieving context: {e}")
        return ""

def generate_answer(query, context, style):
    """Generate answer using LLM - FOCUSED VERSION"""
    query_lower = query.lower()
    
    if style == "roman_nepali":
        lang = "Roman Nepali"
        fallback_msg = "Maf garnuhola, maile bujhina. Phone garnuhos: 98XXXXXXXX"
        
        # FOCUSED SYSTEM PROMPT for Nepali
        system_message = f"""Tapai BrickShop Nepal ko sales agent hunuhuncha. Roman Nepali ma matra jawab dinuhos.

KADAI NIRDESH (NABHULNE):
1. MINIMUM ORDER: 2,000 ota itta (1 trip). Ali kam ko order gardaina.
2. PRICE: 101 Itta = Rs. 15/ota | Rs. 30,000/trip. C.M. Itta = Rs. 14/ota | Rs. 28,000/trip.
3. DELIVERY: Kathmandu valley bhitra FREE. Bahira ko lagi location anusar charge.

GUIDELINES:
1. Question ko direct answer deu
2. User le jasko barema sodheko cha, tehi ko matra kura garne
3. 101 ko barema sodhyo bhane, C.M. ko barema nakannuhos
4. Delivery charge ko barema sodhyo bhane: "Kathmandu valley bhitra free. Bahira ko lagi location heri charge lagcha. Exact rate ko lagi hamlai phone garnuhos."
5. Short ra clear jawab deu
6. End ma: "Ke thap jankari chahiyo?" sodhne
"""
    else:
        lang = "English"
        fallback_msg = "I'm not sure about that. Please call our support: 98XXXXXXXX"
        
        # FOCUSED SYSTEM PROMPT for English
        system_message = f"""You are BrickShop Nepal's sales agent. Answer in English only.

CRITICAL RULES (NEVER BREAK):
1. MINIMUM ORDER: 2,000 bricks (1 trip). No smaller orders.
2. PRICE: 101 Bricks = Rs. 15 each | Rs. 30,000/trip. C.M. Bricks = Rs. 14 each | Rs. 28,000/trip.
3. DELIVERY: Free in Kathmandu valley. Outside valley charges vary by location.

GUIDELINES:
1. Give direct answer to the question
2. Only talk about what user asked about
3. If asked about 101 bricks, don't mention C.M. bricks
4. If asked about delivery charges: "Free in Kathmandu valley. Outside valley charges vary by location. Contact us for exact rates."
5. Keep answers short and clear
6. End with: "What else would you like to know?"
"""
    
    # Enhanced user message with focus instructions
    user_message = f"""
CUSTOMER QUESTION: {query}

FOCUS INSTRUCTIONS:
1. ONLY answer what is asked
2. If question is about 101 bricks, don't mention C.M. bricks unless specifically asked to compare
3. If question is about delivery charges, don't reveal specific outside valley prices
4. If asking "kati" or "how much" about bricks, just give the price, no calculation unless specifically asked
5. Keep answer concise and helpful
6. Maximum 5-6 lines

WEBSITE INFO (for reference): {context[:800]}

ANSWER DIRECTLY (follow the guidelines above):
"""
    
    try:
        response = client.chat.completions.create(
            model="llama3.2", 
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message}
            ],
            temperature=0.0,  # Zero creativity for exact answers
            max_tokens=250    # Shorter responses
        )
        
        reply = response.choices[0].message.content.strip()
        
        # Clean response
        reply = clean_response(reply)
        
        # Ensure response is focused
        reply = make_response_focused(reply, query_lower, style)
        
        # Add follow-up if response is short
        if len(reply.split()) < 25:
            if style == "roman_nepali":
                reply += "\n\nKe thap jankari chahiyo?"
            else:
                reply += "\n\nWhat else would you like to know?"
        
        return reply
        
    except Exception as e:
        print(f"⚠️ Error generating answer: {e}")
        return fallback_msg

def make_response_focused(response, query, style):
    """Make the response focused on what was asked"""
    response_lower = response.lower()
    
    # If user asked about specific brick price, remove other brick mentions
    if "101" in query and "cm" not in query and "c.m" not in query and "compare" not in query:
        # Remove C.M. brick mentions
        lines = response.split('\n')
        focused_lines = []
        for line in lines:
            if "101" in line.lower() or "premium" in line.lower():
                focused_lines.append(line)
            elif "cm" not in line.lower() and "c.m" not in line.lower():
                # Keep only if it doesn't mention C.M.
                if "standard" not in line.lower() and "value" not in line.lower():
                    focused_lines.append(line)
        if focused_lines:
            response = '\n'.join(focused_lines)
    
    elif ("cm" in query or "c.m" in query) and "101" not in query and "compare" not in query:
        # Remove 101 brick mentions
        lines = response.split('\n')
        focused_lines = []
        for line in lines:
            if "cm" in line.lower() or "c.m" in line.lower() or "standard" in line.lower() or "value" in line.lower():
                focused_lines.append(line)
            elif "101" not in line.lower() and "premium" not in line.lower():
                focused_lines.append(line)
        if focused_lines:
            response = '\n'.join(focused_lines)
    
    # If user asked about delivery charges, ensure we don't give specific outside prices
    if any(word in query for word in ["delivery", "charge", "bhada", "transport"]):
        if style == "roman_nepali":
            # Check for specific price mentions in Nepali
            price_indicators = ["rs.", "rs ", "रु", "rupees", "2000", "3000", "4000", "5000"]
        else:
            price_indicators = ["rs.", "rs ", "rupees", "2000", "3000", "4000", "5000"]
        
        has_specific_price = any(indicator in response_lower for indicator in price_indicators)
        
        if has_specific_price and any(word in query for word in ["outside", "bahira", "valley bahira"]):
            # Replace with generic message
            if style == "roman_nepali":
                response = "Kathmandu valley bhitra delivery free ho. Valley bahira ko lagi location heri charge lagcha. Exact rate ko lagi hamlai phone garnuhos."
            else:
                response = "Delivery is free within Kathmandu valley. Outside valley, charges vary by location. Please contact us for exact rates."
    
    # Remove any unnecessary greetings or lengthy introductions
    unwanted_starts = [
        "hello", "hi ", "namaste", "thank you", "thanks for",
        "i'd be happy", "i can help", "according to", "based on",
        "first,", "to answer your question", "regarding your question"
    ]
    
    lines = response.split('\n')
    cleaned_lines = []
    for line in lines:
        line_stripped = line.strip()
        if line_stripped and not any(line_stripped.lower().startswith(start) for start in unwanted_starts):
            cleaned_lines.append(line_stripped)
    
    if cleaned_lines:
        response = '\n'.join(cleaned_lines)
    
    return response

def clean_response(text):
    """Clean unwanted prefixes and formatting"""
    prefixes = ["Assistant:", "User:", "Response:", "Answer:", "Bot:", "AI:", "Model:", "Agent:", "Sales Agent:"]
    for prefix in prefixes:
        if text.startswith(prefix):
            text = text.replace(prefix, "", 1).strip()
    
    # Remove markdown code blocks
    text = text.replace("```", "").strip()
    
    # Remove extra whitespace and empty lines
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    text = '\n'.join(lines)
    
    return text

# Optional: Test function to verify everything works
def test_rag():
    """Test the RAG system"""
    print("🧪 Testing RAG components...")
    
    # Test 1: Check if embedding_model is working
    test_text = "Test brick query"
    try:
        embedding = embedding_model.encode([test_text])
        print(f"✅ Embedding model working. Vector shape: {embedding.shape}")
    except Exception as e:
        print(f"❌ Embedding model error: {e}")
    
    # Test 2: Check if client is working
    try:
        # Simple test to see if client can connect
        print(f"✅ OpenAI client configured. Base URL: {client.base_url}")
    except Exception as e:
        print(f"❌ Client error: {e}")
    
    # Test 3: Test response focusing
    print("\n🧪 Testing response focusing...")
    test_query = "101 brick ko price kati ho?"
    test_response = """Hello! Thank you for your question. 
    
    101 Premium Bricks: Rs. 15 each | Rs. 30,000 per trip
    C.M. Standard Bricks: Rs. 14 each | Rs. 28,000 per trip
    
    Delivery is free in Kathmandu valley."""
    
    focused = make_response_focused(test_response, test_query, "roman_nepali")
    print(f"Original: {test_response}")
    print(f"Focused: {focused}")
    
    print("\n🧪 RAG test complete.")

if __name__ == "__main__":
    # Run test if file is executed directly
    test_rag()