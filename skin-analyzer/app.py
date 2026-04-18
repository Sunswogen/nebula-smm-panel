from flask import Flask, render_template, request, jsonify
import base64
import numpy as np
from PIL import Image
import io
import cv2

app = Flask(__name__)

# Product database with skin type recommendations
PRODUCT_DATABASE = {
    'dry': [
        {'name': 'Hydra Boost Moisturizer', 'brand': 'AquaGlow', 'price': '$45', 'description': 'Deep hydration with hyaluronic acid', 'ingredients': ['Hyaluronic Acid', 'Ceramides', 'Vitamin E']},
        {'name': 'Nourishing Face Oil', 'brand': 'PureBotanics', 'price': '$38', 'description': 'Rich facial oil with natural extracts', 'ingredients': ['Jojoba Oil', 'Rosehip Oil', 'Vitamin C']},
        {'name': 'Gentle Cream Cleanser', 'brand': 'SoftCare', 'price': '$32', 'description': 'Non-foaming cleanser for dry skin', 'ingredients': ['Glycerin', 'Aloe Vera', 'Chamomile']}
    ],
    'oily': [
        {'name': 'Oil-Control Gel Moisturizer', 'brand': 'MatteFinish', 'price': '$42', 'description': 'Lightweight gel that controls excess oil', 'ingredients': ['Niacinamide', 'Salicylic Acid', 'Zinc PCA']},
        {'name': 'Clarifying Toner', 'brand': 'ClearSkin', 'price': '$28', 'description': 'Balances oil production and minimizes pores', 'ingredients': ['Witch Hazel', 'Tea Tree Oil', 'BHA']},
        {'name': 'Foaming Cleanser', 'brand': 'PureClean', 'price': '$30', 'description': 'Deep cleansing without over-drying', 'ingredients': ['Green Tea', 'Salicylic Acid', 'Charcoal']}
    ],
    'combination': [
        {'name': 'Balance+ Moisturizer', 'brand': 'EquiDerm', 'price': '$44', 'description': 'Targets both dry and oily areas', 'ingredients': ['Niacinamide', 'Hyaluronic Acid', 'Peptides']},
        {'name': 'Gentle Exfoliating Serum', 'brand': 'RadiantGlow', 'price': '$52', 'description': 'Smooths texture without irritation', 'ingredients': ['AHA', 'BHA', 'Vitamin B5']},
        {'name': 'pH-Balanced Cleanser', 'brand': 'HarmonySkin', 'price': '$34', 'description': 'Maintains skin barrier while cleansing', 'ingredients': ['Ceramides', 'Green Tea', 'Allantoin']}
    ],
    'sensitive': [
        {'name': 'Calming Barrier Cream', 'brand': 'GentleTouch', 'price': '$48', 'description': 'Soothes and protects sensitive skin', 'ingredients': ['Centella Asiatica', 'Ceramides', 'Oat Extract']},
        {'name': 'Fragrance-Free Serum', 'brand': 'PureEssence', 'price': '$55', 'description': 'Minimal ingredient formula for reactive skin', 'ingredients': ['Hyaluronic Acid', 'Panthenol', 'Allantoin']},
        {'name': 'Micellar Water', 'brand': 'SoftCleanse', 'price': '$26', 'description': 'Gentle makeup remover and cleanser', 'ingredients': ['Micelles', 'Thermal Water', 'Glycerin']}
    ],
    'normal': [
        {'name': 'Daily Defense Moisturizer', 'brand': 'BalancedBeauty', 'price': '$40', 'description': 'All-around hydration and protection', 'ingredients': ['Antioxidants', 'Peptides', 'SPF 30']},
        {'name': 'Brightening Vitamin C Serum', 'brand': 'LuminousGlow', 'price': '$58', 'description': 'Enhances radiance and even tone', 'ingredients': ['Vitamin C', 'Ferulic Acid', 'Vitamin E']},
        {'name': 'Gentle Gel Cleanser', 'brand': 'FreshStart', 'price': '$32', 'description': 'Refreshing cleanse for healthy skin', 'ingredients': ['Aloe Vera', 'Cucumber Extract', 'Green Tea']}
    ]
}

CONCERN_PRODUCTS = {
    'acne': [
        {'name': 'Acne Treatment Gel', 'brand': 'ClearZone', 'price': '$35', 'description': 'Targets breakouts and prevents new ones', 'ingredients': ['Benzoyl Peroxide', 'Salicylic Acid', 'Tea Tree']},
        {'name': 'Pore-Minimizing Serum', 'brand': 'RefineSkin', 'price': '$46', 'description': 'Reduces appearance of pores', 'ingredients': ['Niacinamide', 'Retinol', 'Clay']}
    ],
    'aging': [
        {'name': 'Anti-Aging Retinol Cream', 'brand': 'YouthRenew', 'price': '$65', 'description': 'Reduces fine lines and wrinkles', 'ingredients': ['Retinol', 'Peptides', 'Collagen']},
        {'name': 'Firming Eye Cream', 'brand': 'AgelessEyes', 'price': '$52', 'description': 'Targets crow\'s feet and dark circles', 'ingredients': ['Caffeine', 'Vitamin K', 'Peptides']}
    ],
    'pigmentation': [
        {'name': 'Dark Spot Corrector', 'brand': 'EvenTone', 'price': '$54', 'description': 'Fades hyperpigmentation and sun spots', 'ingredients': ['Vitamin C', 'Kojic Acid', 'Alpha Arbutin']},
        {'name': 'Brightening Mask', 'brand': 'GlowBoost', 'price': '$42', 'description': 'Weekly treatment for radiant skin', 'ingredients': ['Turmeric', 'Niacinamide', 'Licorice Root']}
    ],
    'dehydration': [
        {'name': 'Intense Hydration Mask', 'brand': 'WaterLock', 'price': '$38', 'description': 'Overnight hydration boost', 'ingredients': ['Hyaluronic Acid', 'Squalane', 'Glycerin']},
        {'name': 'Hydrating Essence', 'brand': 'DewySkin', 'price': '$44', 'description': 'Lightweight layer of moisture', 'ingredients': ['Snail Mucin', 'Beta-Glucan', 'Panthenol']}
    ]
}

def analyze_skin_image(image_data):
    """Analyze skin from uploaded image"""
    try:
        # Decode base64 image
        image_bytes = base64.b64decode(image_data.split(',')[1])
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to OpenCV format
        img_array = np.array(image)
        if len(img_array.shape) == 4:  # RGBA
            img_array = cv2.cvtColor(img_array, cv2.COLOR_RGBA2RGB)
        img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        
        # Convert to LAB color space for better skin analysis
        lab = cv2.cvtColor(img_cv, cv2.COLOR_BGR2LAB)
        l_channel = lab[:,:,0]
        a_channel = lab[:,:,1]
        b_channel = lab[:,:,2]
        
        # Calculate skin metrics
        avg_brightness = np.mean(l_channel)
        avg_redness = np.mean(a_channel)
        avg_yellowness = np.mean(b_channel)
        
        # Detect oiliness (based on specular highlights)
        hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
        saturation = hsv[:,:,1]
        value = hsv[:,:,2]
        
        # High value + low saturation indicates oily areas
        oily_mask = cv2.inRange(hsv, (0, 10, 200), (20, 50, 255))
        oiliness_score = np.sum(oily_mask > 0) / oily_mask.size * 100
        
        # Detect dryness (rough texture indicators)
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        texture_score = np.sum(edges > 0) / edges.size * 100
        
        # Analyze redness for sensitivity
        redness_score = (avg_redness - 128) / 128 * 100
        
        # Determine skin type based on analysis
        skin_type = determine_skin_type(oiliness_score, texture_score, redness_score, avg_brightness)
        
        # Detect concerns
        concerns = detect_concerns(img_cv, oiliness_score, redness_score, texture_score)
        
        return {
            'skin_type': skin_type,
            'concerns': concerns,
            'metrics': {
                'oiliness': round(oiliness_score, 2),
                'hydration': round(100 - texture_score, 2),
                'sensitivity': round(abs(redness_score), 2),
                'brightness': round(avg_brightness / 255 * 100, 2)
            }
        }
    except Exception as e:
        print(f"Error analyzing image: {e}")
        return None

def determine_skin_type(oiliness, texture, redness, brightness):
    """Determine skin type from metrics"""
    if oiliness > 60:
        return 'oily'
    elif oiliness < 30 and texture > 40:
        return 'dry'
    elif oiliness > 40 and texture < 30:
        return 'combination'
    elif abs(redness) > 30:
        return 'sensitive'
    else:
        return 'normal'

def detect_concerns(img_cv, oiliness, redness, texture):
    """Detect skin concerns from image"""
    concerns = []
    
    # Acne detection (based on texture and localized dark spots)
    if oiliness > 50 or texture > 50:
        concerns.append('acne')
    
    # Sensitivity/redness
    if abs(redness) > 25:
        concerns.append('sensitivity')
    
    # Dehydration
    if texture > 45:
        concerns.append('dehydration')
    
    # If no specific concerns detected, suggest general maintenance
    if not concerns:
        concerns.append('maintenance')
    
    return concerns

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No image selected'}), 400
    
    # Convert image to base64 for processing
    img_data = base64.b64encode(file.read()).decode('utf-8')
    img_base64 = f'data:image/jpeg;base64,{img_data}'
    
    # Analyze the skin
    result = analyze_skin_image(img_base64)
    
    if result is None:
        return jsonify({'error': 'Failed to analyze image'}), 500
    
    # Get product recommendations
    skin_type = result['skin_type']
    concerns = result['concerns']
    
    recommendations = {
        'skin_type_products': PRODUCT_DATABASE.get(skin_type, []),
        'concern_products': []
    }
    
    for concern in concerns:
        if concern in CONCERN_PRODUCTS:
            recommendations['concern_products'].extend(CONCERN_PRODUCTS[concern])
    
    # Remove duplicates
    seen = set()
    unique_concern_products = []
    for product in recommendations['concern_products']:
        if product['name'] not in seen:
            seen.add(product['name'])
            unique_concern_products.append(product)
    
    recommendations['concern_products'] = unique_concern_products[:4]  # Limit to 4
    
    return jsonify({
        'success': True,
        'analysis': result,
        'recommendations': recommendations
    })

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
