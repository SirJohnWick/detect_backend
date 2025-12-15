"""Streamlit UI for NRC Detection API."""
import streamlit as st
import requests
from PIL import Image
import io
import json
from typing import Optional
import time

# Page configuration
st.set_page_config(
    page_title="NRC Detection UI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .endpoint-section {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar configuration
st.sidebar.title("⚙️ Configuration")
api_base_url = st.sidebar.text_input(
    "API Base URL",
    value="http://localhost:8000",
    help="Enter the FastAPI server base URL"
)
confidence_threshold = st.sidebar.slider(
    "Confidence Threshold",
    min_value=0.0,
    max_value=1.0,
    value=0.9,
    step=0.05,
    help="Set the minimum confidence threshold for NRC detection"
)

# Main header
st.markdown('<div class="main-header">🔍 NRC Detection Interface</div>', unsafe_allow_html=True)
st.markdown("Test your FastAPI backend endpoints with this Streamlit UI")

# Create tabs for different endpoints
tab1, tab2, tab3 = st.tabs(["🏥 Health Check", "🖼️ Detect NRC", "📊 API Info"])

# ==================== TAB 1: Health Check ====================
with tab1:
    st.markdown("### Health Check Endpoint")
    st.markdown('<div class="endpoint-section">', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("**Endpoint:** `GET /api/v1/health`")
        st.markdown("Check if the API service is running and the model is loaded.")
    
    with col2:
        if st.button("🔄 Check Health", key="health_check_btn", use_container_width=True):
            st.markdown('</div>', unsafe_allow_html=True)
            
            with st.spinner("Checking service health..."):
                try:
                    response = requests.get(
                        f"{api_base_url}/api/v1/health",
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Display response
                        st.markdown('<div class="success-box">', unsafe_allow_html=True)
                        st.markdown("#### ✅ Health Check Successful")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Status", data.get("status", "N/A").upper())
                            st.metric("Model Loaded", "✅ Yes" if data.get("model_loaded") else "❌ No")
                        
                        with col2:
                            st.metric("Version", data.get("version", "N/A"))
                            st.metric("Model Path", data.get("model_path", "N/A"))
                        
                        with st.expander("📋 Full Response"):
                            st.json(data)
                        st.markdown('</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="error-box">', unsafe_allow_html=True)
                        st.error(f"❌ Health check failed with status code {response.status_code}")
                        st.write(response.text)
                        st.markdown('</div>', unsafe_allow_html=True)
                
                except requests.exceptions.ConnectionError:
                    st.markdown('<div class="error-box">', unsafe_allow_html=True)
                    st.error(f"❌ Cannot connect to API at {api_base_url}")
                    st.info("Make sure the FastAPI server is running!")
                    st.markdown('</div>', unsafe_allow_html=True)
                except Exception as e:
                    st.markdown('<div class="error-box">', unsafe_allow_html=True)
                    st.error(f"❌ Error: {str(e)}")
                    st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('</div>', unsafe_allow_html=True)
            st.info("Click the button to check the health status of the API")

# ==================== TAB 2: Detect NRC ====================
with tab2:
    st.markdown("### NRC Detection Endpoint")
    st.markdown('<div class="endpoint-section">', unsafe_allow_html=True)
    st.markdown("**Endpoint:** `POST /api/v1/detect`")
    st.markdown("Upload an image to detect NRC cards using the YOLOv8 model.")
    st.markdown('</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1], gap="large")
    
    with col1:
        st.markdown("### 📤 Upload Image")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose an image file",
            type=["png", "jpg", "jpeg", "bmp", "tiff", "webp"],
            help="Supported formats: PNG, JPG, JPEG, BMP, TIFF, WEBP"
        )
        
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_column_width=True)
            
            # Display image info
            st.markdown("#### 📊 Image Information")
            col_info1, col_info2 = st.columns(2)
            with col_info1:
                st.metric("Format", image.format if hasattr(image, 'format') else "N/A")
                st.metric("Size", f"{image.width}x{image.height} px")
            with col_info2:
                st.metric("File Size", f"{uploaded_file.size / 1024:.2f} KB")
    
    with col2:
        st.markdown("### 🎯 Detection Results")
        
        if uploaded_file is not None:
            # Detection button
            if st.button("🚀 Run Detection", use_container_width=True, key="detect_btn"):
                with st.spinner("Running NRC detection... This may take a moment."):
                    try:
                        # Prepare the request
                        files = {
                            "file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)
                        }
                        params = {
                            "confidence_threshold": confidence_threshold
                        }
                        
                        # Send request
                        start_time = time.time()
                        response = requests.post(
                            f"{api_base_url}/api/v1/detect",
                            files=files,
                            params=params,
                            timeout=30
                        )
                        elapsed_time = time.time() - start_time
                        
                        if response.status_code == 200:
                            data = response.json()
                            
                            st.markdown('<div class="success-box">', unsafe_allow_html=True)
                            st.markdown("#### ✅ Detection Successful")
                            
                            # Display results
                            col_res1, col_res2 = st.columns(2)
                            with col_res1:
                                st.metric(
                                    "Detections Found",
                                    data.get("detections_count", 0),
                                    delta="NRC Detected" if data.get("is_detected") else "No NRC"
                                )
                            with col_res2:
                                st.metric("Processing Time", f"{elapsed_time:.2f}s")
                            
                            st.markdown("**Message:** " + data.get("message", "N/A"))
                            
                            # Display detections
                            if data.get("is_detected"):
                                st.markdown("#### 📍 Detection Details")
                                detections = data.get("detections", [])
                                
                                for idx, detection in enumerate(detections, 1):
                                    col_det1, col_det2 = st.columns(2)
                                    with col_det1:
                                        st.metric(
                                            f"Detection #{idx} - Confidence",
                                            f"{detection['confidence']:.2%}"
                                        )
                                    with col_det2:
                                        bbox = detection['bbox']
                                        st.metric(
                                            f"Detection #{idx} - Bbox",
                                            f"[{', '.join([f'{v:.1f}' for v in bbox])}]"
                                        )
                            
                            # Full response
                            with st.expander("📋 Full Response JSON"):
                                st.json(data)
                            
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="error-box">', unsafe_allow_html=True)
                            st.error(f"❌ Detection failed with status code {response.status_code}")
                            st.write(response.text)
                            st.markdown('</div>', unsafe_allow_html=True)
                    
                    except requests.exceptions.ConnectionError:
                        st.markdown('<div class="error-box">', unsafe_allow_html=True)
                        st.error(f"❌ Cannot connect to API at {api_base_url}")
                        st.info("Make sure the FastAPI server is running!")
                        st.markdown('</div>', unsafe_allow_html=True)
                    except requests.exceptions.Timeout:
                        st.markdown('<div class="error-box">', unsafe_allow_html=True)
                        st.error("❌ Request timed out. The detection took too long.")
                        st.markdown('</div>', unsafe_allow_html=True)
                    except Exception as e:
                        st.markdown('<div class="error-box">', unsafe_allow_html=True)
                        st.error(f"❌ Error: {str(e)}")
                        st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("Upload an image and click 'Run Detection' to analyze it")
        else:
            st.info("👆 Upload an image to the left to get started")

# ==================== TAB 3: API Info ====================
with tab3:
    st.markdown("### API Information")
    
    if st.button("📡 Fetch API Info", key="api_info_btn", use_container_width=True):
        with st.spinner("Fetching API information..."):
            try:
                response = requests.get(f"{api_base_url}/", timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    st.markdown('<div class="info-box">', unsafe_allow_html=True)
                    st.markdown("#### 📊 API Details")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("API Name", data.get("name", "N/A"))
                        st.metric("Version", data.get("version", "N/A"))
                    with col2:
                        st.text("")
                    
                    st.markdown("**Description:** " + data.get("description", "N/A"))
                    
                    st.markdown("#### 🔗 Available Endpoints")
                    endpoints = data.get("endpoints", {})
                    for endpoint_name, endpoint_desc in endpoints.items():
                        st.markdown(f"- **{endpoint_name}:** `{endpoint_desc}`")
                    
                    with st.expander("📋 Full Response JSON"):
                        st.json(data)
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.error(f"❌ Failed to fetch API info: {response.status_code}")
            
            except requests.exceptions.ConnectionError:
                st.error(f"❌ Cannot connect to API at {api_base_url}")
                st.info("Make sure the FastAPI server is running!")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    else:
        st.info("Click the button to fetch API information")

# ==================== Footer ====================
st.markdown("---")
st.markdown("""
### 📚 How to use this interface:

1. **Configure API**: Set the API base URL and confidence threshold in the sidebar
2. **Health Check**: Verify the API service and model are running properly
3. **Detect NRC**: Upload an image and run detection to find NRC cards
4. **API Info**: View available endpoints and API information

**Note:** Make sure your FastAPI server is running before using these endpoints!
Run the server with: `python run.py` or `./start.sh`
""")
