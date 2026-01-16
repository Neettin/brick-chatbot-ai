def detect_intent(text):
    """
    Enhanced intent detection with brick-specific handling
    Returns intent strings that match responses.py keys
    """
    text = text.lower().strip()
    
    # 1. FIRST check for RETURN/EXCHANGE POLICY (HIGHEST PRIORITY)
    return_keywords = ["return", "firta", "exchange", "bad", "defective", "broken", "crack", "replace", "warranty", "guarantee", "ramro bhayena", "naramro", "defect"]
    if any(word in text for word in return_keywords):
        return "return_inquiry"
    
    # 2. Check for TIME/SCHEDULE inquiries (BEFORE delivery inquiry)
    # SPECIFIC: Only trigger time_inquiry if it's about TIME, not CHARGE
    time_keywords = ["time", "schedule", "when", "kahile", "delivery time", "pickup time", "duration", "how long", "fast", "quick"]
    
    # Check if query is specifically about delivery TIME (not charge)
    has_time_word = any(word in text for word in time_keywords)
    has_charge_word = any(word in text for word in ["charge", "bhada", "cost", "rate", "price", "bhav"])
    
    if has_time_word and not has_charge_word:
        return "time_inquiry"
    
    # Also check for "kati lagcha" but only if it's about TIME context
    if "kati lagcha" in text or "kati lagne" in text:
        # Check context: if talking about "charge", it's not time inquiry
        if "charge" not in text and "bhada" not in text and "cost" not in text:
            return "time_inquiry"
    
    # 3. Check for SPECIFIC BRICK PRICE INQUIRIES (HIGH PRIORITY)
    price_keywords = ["price", "cost", "rate", "charge", "paisa", "bhav", "kati", "how much", "damm", "dam", "kitne"]
    
    # Check for 101 brick price inquiry - BEFORE availability inquiry
    if "101" in text and any(price_word in text for price_word in price_keywords):
        return "101_price_inquiry"
    
    # Check for C.M. brick price inquiry - BEFORE availability inquiry
    if ("cm" in text or "c.m" in text or "c m" in text) and any(price_word in text for price_word in price_keywords):
        return "cm_price_inquiry"
    
    # Check for general price inquiry
    if any(price_word in text for price_word in price_keywords) and ("brick" in text or "itta" in text or "bricks" in text):
        return "price_inquiry"
    
    # 4. Check for brick selection/advice questions
    selection_keywords = ["which better", "which brick", "which one", "better", "ramro", "recommend", "suggest", "salaah", "advice", "lida ramro"]
    if any(word in text for word in selection_keywords) and ("brick" in text or "itta" in text):
        # But NOT if it's about return/bad quality
        if "firta" not in text and "ramro bhayena" not in text:
            return "selection_inquiry"
    
    # 5. Check for brick availability questions
    availability_keywords = ["what bricks", "which bricks", "kuna kuna", "k k", "types of", "variety", "kasto kasto"]
    snga_keywords = ["snga", "sanga", "pasal ma", "shop ma", "have", "available", "uplabda", "upply", "offer", "sell"]
    
    if any(avail_word in text for avail_word in availability_keywords) or any(snga_word in text for snga_word in snga_keywords):
        if "itta" in text or "brick" in text:
            return "availability_inquiry"
    
    # 6. ADVANCE BOOKING INQUIRY
    advance_keywords = ["advance booking", "advance book", "booking", "reserve", "kasari garne", "how to book"]
    if any(word in text for word in advance_keywords):
        return "advance_booking_inquiry"
    
    # 7. DELIVERY INQUIRY (general delivery, not time-specific)
    delivery_keywords = ["delivery", "deliver", "pathaunu", "pathaune", "shipping", "transport", "charge", "bhada", "freight", "drop", "pickup"]
    if any(word in text for word in delivery_keywords):
        return "delivery_inquiry"
    
    # 8. BRICK COMPARISON
    comparison_words = ["difference", "farak", "compare", "kasto", "vs", "versus", "ke"]
    if any(word in text for word in comparison_words) and ("101" in text or "cm" in text or "c.m" in text or "brick" in text or "itta" in text):
        return "comparison_inquiry"
    
    # 9. CONTACT REQUESTS
    contact_patterns = ["contact", "phone", "number", "mobile", "call", "phone number", "whatsapp", "email", "address", "kaha", "where", "location"]
    if any(word in text for word in contact_patterns):
        return "contact"
    
    # 10. GREETINGS (Only if no brick keywords found)
    greeting_patterns = ["hi", "hello", "namaste", "hey", "namaskar", "good morning", "good afternoon", "good evening"]
    if any(word in text for word in greeting_patterns):
        # Check if it's JUST a greeting (no brick context)
        brick_context_words = ["brick", "itta", "price", "delivery", "cost", "bhav", "order", "booking"]
        has_brick_context = any(word in text for word in brick_context_words)
        
        if not has_brick_context:
            return "greeting"
        # If has brick context, continue to other intents
    
    # 11. HELP/ASSISTANCE
    help_patterns = ["help", "sahayog", "assist", "support", "madat", "guidance", "problem", "issue", "trouble"]
    if any(word in text for word in help_patterns):
        return "assistance"
    
    # 12. SERVICE/BUSINESS INQUIRY
    service_patterns = ["service", "inventory", "offer", "sell", "provide", "do you have", "do you sell", "product", "item", "stock", "available"]
    if any(word in text for word in service_patterns):
        return "service_inquiry"
    
    # 13. BULK/ADVANCE BOOKING
    bulk_keywords = ["bulk", "discount", "dherai", "wholesale", "wholesale price", "large order", "many", "lot", "rate down", "rate ghati"]
    if any(word in text for word in bulk_keywords):
        return "bulk_inquiry"
    
    # 14. QUALITY INQUIRY
    quality_keywords = ["quality", "kasto", "majbut", "strong", "durable", "standard", "grade", "test", "check"]
    if any(word in text for word in quality_keywords) and ("brick" in text or "itta" in text):
        return "quality_inquiry"
    
    # 15. CALCULATION REQUESTS
    calc_keywords = ["calculate", "kati chahiyo", "how many", "kati ota", "count", "quantity", "number of", "measure", "size", "wall", "feet", "ft", "inch"]
    if any(word in text for word in calc_keywords):
        return "calculation_inquiry"
    
    # 16. MINIMUM ORDER
    min_order_keywords = ["minimum", "kamti", "least", "small", "500", "1000", "1500", "1800", "1900"]
    if any(word in text for word in min_order_keywords) and any(brick_word in text for brick_word in ["brick", "itta", "ota", "piece"]):
        return "minimum_order"
    
    # 17. PAYMENT METHODS
    payment_keywords = ["payment", "pay", "cash", "esewa", "khalti", "bank", "transfer", "credit", "card", "online payment", "advance payment"]
    if any(word in text for word in payment_keywords):
        return "payment_inquiry"
    
    # 18. DEFAULT: Send to RAG for complex queries
    return "unknown"