let selectedImage = null;

// Image upload handling
const imageInput = document.getElementById('imageInput');
const uploadArea = document.getElementById('uploadArea');
const previewContainer = document.getElementById('previewContainer');
const imagePreview = document.getElementById('imagePreview');
const analyzeSection = document.getElementById('analyzeSection');

imageInput.addEventListener('change', handleImageSelect);

// Drag and drop functionality
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.style.borderColor = '#ff6b9d';
    uploadArea.style.background = 'rgba(255, 107, 157, 0.1)';
});

uploadArea.addEventListener('dragleave', (e) => {
    e.preventDefault();
    uploadArea.style.borderColor = '#f8a5c2';
    uploadArea.style.background = 'transparent';
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.style.borderColor = '#f8a5c2';
    uploadArea.style.background = 'transparent';
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        imageInput.files = files;
        handleImageSelect();
    }
});

uploadArea.addEventListener('click', () => {
    imageInput.click();
});

function handleImageSelect() {
    const file = imageInput.files[0];
    if (file) {
        // Validate file type
        if (!file.type.match('image.*')) {
            alert('Please select an image file');
            return;
        }

        // Validate file size (max 5MB)
        if (file.size > 5 * 1024 * 1024) {
            alert('File size should be less than 5MB');
            return;
        }

        selectedImage = file;

        // Display preview
        const reader = new FileReader();
        reader.onload = (e) => {
            imagePreview.src = e.target.result;
            uploadArea.style.display = 'none';
            previewContainer.style.display = 'block';
            analyzeSection.style.display = 'block';
        };
        reader.readAsDataURL(file);
    }
}

function resetUpload() {
    selectedImage = null;
    imageInput.value = '';
    imagePreview.src = '';
    uploadArea.style.display = 'block';
    previewContainer.style.display = 'none';
    analyzeSection.style.display = 'none';
    document.getElementById('results').style.display = 'none';
}

async function analyzeSkin() {
    if (!selectedImage) {
        alert('Please select an image first');
        return;
    }

    // Show loading
    document.getElementById('loading').style.display = 'block';
    document.getElementById('analyzeSection').style.display = 'none';
    document.getElementById('results').style.display = 'none';

    try {
        // Create FormData
        const formData = new FormData();
        formData.append('image', selectedImage);

        // Send to backend
        const response = await fetch('/analyze', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error('Analysis failed');
        }

        const data = await response.json();

        if (data.success) {
            displayResults(data);
        } else {
            throw new Error(data.error || 'Analysis failed');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to analyze skin. Please try again with a clear face image.');
        resetUpload();
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

function displayResults(data) {
    const analysis = data.analysis;
    const recommendations = data.recommendations;

    // Display skin type
    document.getElementById('skinTypeDisplay').textContent = 
        analysis.skin_type.charAt(0).toUpperCase() + analysis.skin_type.slice(1);

    // Display metrics
    const metricsGrid = document.getElementById('metricsGrid');
    metricsGrid.innerHTML = `
        <div class="metric-item">
            <div class="metric-label">Oiliness</div>
            <div class="metric-value">${analysis.metrics.oiliness}%</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Hydration</div>
            <div class="metric-value">${analysis.metrics.hydration}%</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Sensitivity</div>
            <div class="metric-value">${analysis.metrics.sensitivity}%</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Brightness</div>
            <div class="metric-value">${analysis.metrics.brightness}%</div>
        </div>
    `;

    // Display concerns
    const concernsList = document.getElementById('concernsList');
    concernsList.innerHTML = analysis.concerns.map(concern => 
        `<span class="concern-tag">${concern}</span>`
    ).join('');

    // Display skin type products
    displayProducts('skinTypeProducts', recommendations.skin_type_products);

    // Display concern products
    displayProducts('concernProducts', recommendations.concern_products);

    // Show results section
    document.getElementById('results').style.display = 'block';
}

function displayProducts(containerId, products) {
    const container = document.getElementById(containerId);
    
    if (products.length === 0) {
        container.innerHTML = '<p>No specific products recommended for this category.</p>';
        return;
    }

    container.innerHTML = products.map(product => `
        <div class="product-card">
            <div class="product-name">${product.name}</div>
            <div class="product-brand">${product.brand}</div>
            <div class="product-description">${product.description}</div>
            <div class="product-price">${product.price}</div>
            <div class="product-ingredients">
                ${product.ingredients.map(ing => 
                    `<span class="ingredient-tag">${ing}</span>`
                ).join('')}
            </div>
        </div>
    `).join('');
}

function switchTab(tabName) {
    const skinTypeProducts = document.getElementById('skinTypeProducts');
    const concernProducts = document.getElementById('concernProducts');
    const tabs = document.querySelectorAll('.tab-btn');

    tabs.forEach(tab => tab.classList.remove('active'));

    if (tabName === 'skinType') {
        skinTypeProducts.style.display = 'grid';
        concernProducts.style.display = 'none';
        tabs[0].classList.add('active');
    } else {
        skinTypeProducts.style.display = 'none';
        concernProducts.style.display = 'grid';
        tabs[1].classList.add('active');
    }
}

// Initialize - ensure sections are hidden on load
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('analyzeSection').style.display = 'none';
    document.getElementById('loading').style.display = 'none';
    document.getElementById('results').style.display = 'none';
});
