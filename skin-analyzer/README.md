# Skin Analyzer & Product Recommender App

An AI-powered web application that analyzes skin from uploaded images and provides personalized skincare product recommendations.

## Features

- **Image Upload**: Upload your selfie via click or drag-and-drop
- **Skin Analysis**: AI-powered analysis of skin type and concerns
- **Skin Metrics**: Detailed metrics including:
  - Oiliness level
  - Hydration level
  - Sensitivity level
  - Brightness level
- **Product Recommendations**: Personalized product suggestions based on:
  - Your skin type (Dry, Oily, Combination, Sensitive, Normal)
  - Your specific skin concerns (Acne, Aging, Pigmentation, Dehydration)

## Tech Stack

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript
- **Image Processing**: OpenCV, NumPy, PIL
- **Analysis**: Computer vision techniques for skin analysis

## Installation

1. Navigate to the project directory:
```bash
cd /workspace/skin-analyzer
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

5. Open your browser and navigate to:
```
http://localhost:5000
```

## How It Works

### Skin Analysis Algorithm

The application uses computer vision techniques to analyze skin:

1. **Color Space Analysis**: Converts images to LAB color space for accurate skin tone analysis
2. **Oiliness Detection**: Analyzes specular highlights in HSV color space
3. **Texture Analysis**: Uses edge detection to assess skin texture
4. **Redness Detection**: Measures redness levels for sensitivity assessment

### Product Recommendation System

The system recommends products based on:

- **Skin Type Products**: Cleansers, moisturizers, and treatments specific to your skin type
- **Concern-Based Products**: Targeted treatments for specific skin concerns

## Project Structure

```
skin-analyzer/
├── app.py                 # Flask backend with analysis logic
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css     # Styling
│   ├── js/
│   │   └── app.js        # Frontend JavaScript
│   └── images/           # For user uploads (optional)
└── README.md             # This file
```

## Usage Tips

For best results:
- Use a well-lit, clear face image
- Ensure your face is clearly visible
- Avoid heavy makeup or filters
- Use recent photos for accurate analysis

## Disclaimer

This application provides AI-generated estimates for educational and informational purposes only. The analysis should not replace professional dermatological advice. Always consult with a qualified dermatologist for skin concerns.

## License

This project is for educational/demo purposes.
