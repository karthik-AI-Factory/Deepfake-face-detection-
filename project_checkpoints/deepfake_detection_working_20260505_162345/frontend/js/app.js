// filepath: frontend/js/app.js
const API_BASE = 'http://localhost:5000/api';

// DOM Elements
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const previewSection = document.getElementById('previewSection');
const previewImage = document.getElementById('previewImage');
const fileName = document.getElementById('fileName');
const clearBtn = document.getElementById('clearBtn');
const analyzeBtn = document.getElementById('analyzeBtn');
const resultsSection = document.getElementById('resultsSection');
const loadingOverlay = document.getElementById('loadingOverlay');
const statusDot = document.getElementById('statusDot');
const statusText = document.getElementById('statusText');

// Result elements
const resultIcon = document.getElementById('resultIcon');
const resultLabel = document.getElementById('resultLabel');
const confidenceBadge = document.getElementById('confidenceBadge');
const fakeBar = document.getElementById('fakeBar');
const realBar = document.getElementById('realBar');
const fakeValue = document.getElementById('fakeValue');
const realValue = document.getElementById('realValue');

// State
let selectedFile = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkAPIStatus();
    setupEventListeners();
});

// Event Listeners
function setupEventListeners() {
    // Click to upload
    dropZone.addEventListener('click', () => fileInput.click());
    
    // File input change
    fileInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    dropZone.addEventListener('dragover', handleDragOver);
    dropZone.addEventListener('dragleave', handleDragLeave);
    dropZone.addEventListener('drop', handleDrop);
    
    // Clear button
    clearBtn.addEventListener('click', clearSelection);
    
    // Analyze button
    analyzeBtn.addEventListener('click', analyzeImage);
}

// Check API Status
async function checkAPIStatus() {
    try {
        const response = await fetch(`${API_BASE}/status`);
        const data = await response.json();
        
        if (data.status === 'ready' || data.status === 'model_not_loaded') {
            statusDot.classList.add('connected');
            statusText.textContent = 'API Connected - Ready to analyze';
        } else {
            statusDot.classList.add('error');
            statusText.textContent = 'API Error';
        }
    } catch (error) {
        statusDot.classList.add('error');
        statusText.textContent = 'Cannot connect to API';
    }
}

// File Handling
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        processFile(file);
    }
}

function handleDragOver(e) {
    e.preventDefault();
    dropZone.classList.add('drag-over');
}

function handleDragLeave(e) {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
}

function handleDrop(e) {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
    
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        processFile(file);
    }
}

function processFile(file) {
    selectedFile = file;
    
    // Show preview
    const reader = new FileReader();
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        fileName.textContent = file.name;
        previewSection.style.display = 'block';
        dropZone.style.display = 'none';
        analyzeBtn.disabled = false;
    };
    reader.readAsDataURL(file);
}

function clearSelection() {
    selectedFile = null;
    fileInput.value = '';
    previewSection.style.display = 'none';
    dropZone.style.display = 'block';
    analyzeBtn.disabled = true;
    resultsSection.style.display = 'none';
}

// Analyze Image
async function analyzeImage() {
    if (!selectedFile) return;
    
    showLoading(true);
    
    const formData = new FormData();
    formData.append('file', selectedFile);
    
    try {
        const response = await fetch(`${API_BASE}/predict`, {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.error) {
            alert(`Error: ${result.error}`);
        } else {
            displayResults(result);
        }
    } catch (error) {
        alert('Failed to analyze image. Please try again.');
        console.error(error);
    } finally {
        showLoading(false);
    }
}

// Display Results
function displayResults(result) {
    resultsSection.style.display = 'block';
    
    const isFake = result.prediction === 'Fake';
    
    // Update result icon
    resultIcon.className = `result-icon ${isFake ? 'fake' : 'real'}`;
    resultIcon.innerHTML = isFake 
        ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>'
        : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>';
    
    // Update result label
    resultLabel.className = `result-label ${isFake ? 'fake' : 'real'}`;
    resultLabel.textContent = result.prediction;
    
    // Update confidence
    confidenceBadge.textContent = `${result.confidence.toFixed(1)}%`;
    
    // Update probability bars
    fakeBar.style.width = `${result.fake_probability}%`;
    realBar.style.width = `${result.real_probability}%`;
    
    fakeValue.textContent = `${result.fake_probability.toFixed(1)}%`;
    realValue.textContent = `${result.real_probability.toFixed(1)}%`;
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Loading Overlay
function showLoading(show) {
    loadingOverlay.style.display = show ? 'flex' : 'none';
}