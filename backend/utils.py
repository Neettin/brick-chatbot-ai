import re

def detect_language_style(text):
    """
    Improved language detection for BrickShop Nepal
    Focuses on detecting Nepali queries correctly
    """
    text_lower = text.lower().strip()
    
    # Clean text of punctuation
    clean_text = re.sub(r'[^\w\s]', ' ', text_lower)
    words = clean_text.split()
    
    # CRITICAL NEPALI INDICATORS - If ANY of these appear, it's definitely Nepali
    strong_nepali_indicators = [
        "ko", "cha", "ho", "kati", "kasari", "tapai", "malai", 
        "huncha", "bhayeko", "garnu", "pardacha", "itta", "ota",
        "bhav", "bhada", "pathaunu", "ramro", "kasto", "ki", "ra",
        "ma", "le", "lai", "sanga", "bata", "bhanda", "bhanne",
        "hajur", "snga", "kun", "kuna", "lida", "hola", "salaah",
        "majbut", "ke", "chha", "ani", "tara", "paisa", "thap",
        "dherai", "kam", "jasto", "bhayo", "huncha", "pardaina"
    ]
    
    # Extended Nepali keywords (Romanized)
    nepali_words = {
        # Common words
        "kati", "cha", "ho", "kasari", "tapai", "hami", "yo", "chha", "ma",
        "timi", "ani", "tara", "kina", "hoina", "garne", "bhayeko", "ramro",
        "chaina", "huncha", "paisa", "malai", "kasto", "re", "hai", "bhanne",
        "k", "ke", "ko", "ki", "ra", "bhanda", "bata", "lai", "le", "sanga",
        
        # Question words
        "kaha", "kasko", "kasle", "kun", "kuna", "kunai", "kati", "kaile",
        
        # Brick specific
        "itta", "itah", "trip", "gaadi", "load", "pathaunus", "pathaune", "chaiyo", 
        "bhav", "rate", "bhada", "pahile", "pachi", "majbut", "dam", "kitab",
        "jhyal", "bhitt", "pillar", "foundation", "compound", "ota", "wota",
        "khar", "kharcha", "saman", "mal", "saman", "uplabda", "upply"
    }
    
    # Common English construction terms
    english_words = {
        "brick", "price", "delivery", "cost", "quality", "order", "book",
        "payment", "advance", "discount", "trip", "unit", "construction",
        "wall", "house", "building", "project", "schedule", "time",
        "what", "how", "where", "when", "which", "who", "why",
        "the", "is", "are", "am", "do", "does", "can", "could", "will",
        "please", "thank", "thanks", "hello", "hi", "hey", "better",
        "available", "have", "supply", "offer", "sell", "types", "kind"
    }
    
    # FIRST: Check for strong Nepali indicators (immediate detection)
    for word in words:
        if word in strong_nepali_indicators:
            return "roman_nepali"
    
    # SECOND: Check if query contains brick-specific Nepali terms
    brick_nepali_terms = ["itta", "ota", "bhav", "bhada", "pathaunu", "snga", "sanga"]
    for term in brick_nepali_terms:
        if term in text_lower:
            return "roman_nepali"
    
    # THIRD: Count-based detection (fallback)
    nepali_count = 0
    english_count = 0
    
    for word in words:
        if word in nepali_words:
            nepali_count += 1
        elif word in english_words:
            english_count += 1
    
    # Weighted scoring
    # Double weight for common Nepali particles
    for word in words:
        if word in ["ko", "cha", "ho", "le", "lai", "ma", "ra"]:
            nepali_count += 2
    
    # Double weight for English question words
    for word in words:
        if word in ["what", "how", "where", "when", "which", "who", "why"]:
            english_count += 2
    
    # Decision logic with thresholds
    if nepali_count >= 1 and english_count == 0:
        return "roman_nepali"
    elif english_count >= 1 and nepali_count == 0:
        return "english"
    elif nepali_count > english_count:
        return "roman_nepali"
    elif english_count > nepali_count:
        return "english"
    else:
        # Tiebreaker: Check for specific patterns
        has_nepali_pattern = any(pattern in text_lower for pattern in [" ko ", " cha ", " ho ", " lai ", " le "])
        has_english_pattern = any(pattern in text_lower for pattern in ["what", "how", "which", "the ", "is ", "are "])
        
        if has_nepali_pattern and not has_english_pattern:
            return "roman_nepali"
        else:
            # Default to English for mixed queries without clear indicators
            return "english"

# Test function
def test_language_detection():
    """Test the language detection function"""
    test_cases = [
        ("which brick is better?", "english"),
        ("hajur snga itta uplabda cha?", "roman_nepali"),
        ("kun itta lida better hola?", "roman_nepali"),
        ("what bricks do you have?", "english"),
        ("101 brick ko price kati ho?", "roman_nepali"),
        ("delivery charge kati lagcha?", "roman_nepali"),
        ("how much is delivery?", "english"),
        ("namaste", "roman_nepali"),
        ("hello", "english"),
        ("itta quality kasto cha?", "roman_nepali"),
        ("brick price k ho?", "roman_nepali"),
        ("advance booking kasari garne?", "roman_nepali"),
        ("contact number k ho?", "roman_nepali")
    ]
    
    print("🧪 Testing Language Detection:")
    print("-" * 60)
    
    all_passed = True
    for query, expected in test_cases:
        result = detect_language_style(query)
        passed = result == expected
        status = "✅" if passed else "❌"
        
        if not passed:
            all_passed = False
            
        print(f"{status} Query: '{query}'")
        print(f"   Expected: {expected}, Got: {result}")
        print("-" * 40)
    
    if all_passed:
        print("\n🎉 All tests passed!")
    else:
        print("\n⚠️ Some tests failed!")
    
    return all_passed

if __name__ == "__main__":
    test_language_detection()