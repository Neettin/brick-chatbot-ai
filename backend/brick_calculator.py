"""
Brick Calculator Module for BrickShop Nepal
"""

def calculate_bricks_required(dimensions, brick_type="cm"):
    """
    Calculate bricks needed for a wall
    
    Args:
        dimensions: dict with 'length_ft', 'height_ft', 'thickness_inches'
        brick_type: '101' or 'cm'
    
    Returns:
        dict with calculation details
    """
    # Default values if not provided
    thickness = dimensions.get('thickness_inches', 4.5)
    length = dimensions.get('length_ft', 10)
    height = dimensions.get('height_ft', 10)
    
    # Bricks per square foot based on thickness
    bricks_per_sqft = {
        4.5: 9,   # 4.5 inch wall
        9.0: 18   # 9 inch wall
    }
    
    # Get bricks per sq ft or default to 9
    bricks_per = bricks_per_sqft.get(float(thickness), 9)
    
    # Calculate area
    area_sqft = length * height
    
    # Calculate bricks
    bricks_needed = area_sqft * bricks_per
    
    # Add 5% wastage
    total_with_wastage = bricks_needed * 1.05
    
    # Calculate trips needed (2000 bricks per trip)
    trips_needed = total_with_wastage / 2000
    full_trips = int(trips_needed) + (1 if trips_needed % 1 > 0 else 0)
    
    # Calculate cost
    price_per_brick = 15 if brick_type == "101" else 14
    cost = full_trips * (2000 * price_per_brick)
    
    return {
        "area_sqft": round(area_sqft, 2),
        "bricks_needed": int(total_with_wastage),
        "trips_needed": full_trips,
        "estimated_cost": int(cost),
        "brick_type": brick_type,
        "price_per_brick": price_per_brick
    }


def estimate_project_cost(total_bricks, brick_type="cm"):
    """
    Simple estimation for total brick count
    """
    price_per_brick = 15 if brick_type == "101" else 14
    trips = total_bricks / 2000
    full_trips = int(trips) + (1 if trips % 1 > 0 else 0)
    
    return {
        "total_bricks": total_bricks,
        "trips_required": full_trips,
        "total_cost": full_trips * 2000 * price_per_brick,
        "cost_per_brick": price_per_brick
    }


# Quick test function
if __name__ == "__main__":
    # Test the calculator
    test_dims = {
        "length_ft": 10,
        "height_ft": 10,
        "thickness_inches": 4.5,
        "brick_type": "cm"
    }
    
    result = calculate_bricks_required(test_dims)
    print("Test Calculation Result:")
    print(f"Wall: {test_dims['length_ft']}ft x {test_dims['height_ft']}ft")
    print(f"Bricks needed: {result['bricks_needed']}")
    print(f"Trips: {result['trips_needed']}")
    print(f"Cost: Rs. {result['estimated_cost']:,}")