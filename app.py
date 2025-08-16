"""
Food Quality Classifier - Gradio Interface for Hugging Face Spaces
AI-powered food quality assessment system
"""

import gradio as gr
import os
import numpy as np
from PIL import Image
import tempfile
from datetime import datetime
from food_classifier import FoodQualityClassifier
import json

# Initialize the food classifier
print("🚀 Initializing Food Quality Classifier...")
classifier = FoodQualityClassifier()

def classify_food_quality(image, food_type):
    """
    Classify food quality from uploaded image
    
    Args:
        image: PIL Image object
        food_type: Selected food type
    
    Returns:
        Tuple of (result_text, confidence_plot, detailed_info)
    """
    try:
        if image is None:
            return "❌ Please upload an image", None, "No image provided"
        
        # Save uploaded image temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
            image.save(tmp_file.name)
            temp_path = tmp_file.name
        
        # Classify the image
        print(f"🔍 Classifying {food_type} image...")
        result = classifier.classify_image(temp_path, food_type)
        
        # Clean up temporary file
        os.unlink(temp_path)
        
        # Format results
        quality = result['quality']
        confidence = result['confidence']
        probabilities = result['probabilities']
        
        # Create result text
        result_text = f"""
## 🍎 Food Quality Assessment

**Food Type:** {food_type.title()}
**Quality:** {quality}
**Confidence:** {confidence:.1%}

### Probability Breakdown:
- 🔴 **Poor:** {probabilities['poor']:.1%}
- 🟡 **Average:** {probabilities['average']:.1%}
- 🟢 **Good:** {probabilities['good']:.1%}

**Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        # Create confidence plot data
        plot_data = [
            ["Poor", probabilities['poor']],
            ["Average", probabilities['average']], 
            ["Good", probabilities['good']]
        ]
        
        # Detailed info as JSON
        detailed_info = json.dumps(result, indent=2)
        
        # Add demo mode info if applicable
        if result.get('demo_mode'):
            result_text += "\n⚠️ **Note:** " + result.get('note', 'Demo mode active')
        
        return result_text, plot_data, detailed_info
        
    except Exception as e:
        error_msg = f"❌ Classification failed: {str(e)}"
        print(f"Error: {error_msg}")
        return error_msg, None, str(e)

def get_model_info():
    """Get information about loaded models"""
    try:
        models_info = classifier.get_models_info()
        status = classifier.get_model_status()
        
        info_text = f"""
## 🤖 Model Information

**Available Models:** {len(models_info)}
**Status:** {status['status']}

### Loaded Models:
"""
        for model_name, info in models_info.items():
            status_emoji = "✅" if info['status'] == 'loaded' else "⏳"
            info_text += f"- {status_emoji} **{model_name.title()}:** {info['status']}\n"
        
        return info_text
    except Exception as e:
        return f"❌ Error getting model info: {str(e)}"

# Create Gradio interface
def create_interface():
    with gr.Blocks(
        title="🍎 Food Quality Classifier",
        theme=gr.themes.Soft(),
        css="""
        .gradio-container {
            max-width: 1200px;
            margin: auto;
        }
        .header {
            text-align: center;
            padding: 20px;
            background: linear-gradient(90deg, #ff6b6b, #4ecdc4);
            color: white;
            border-radius: 10px;
            margin-bottom: 20px;
        }
        """
    ) as demo:
        
        # Header
        gr.Markdown("""
        <div class="header">
            <h1>🍎 AI Food Quality Classifier</h1>
            <p>Upload an image of fruits or vegetables to assess their quality using AI</p>
        </div>
        """)
        
        with gr.Row():
            with gr.Column(scale=1):
                # Input section
                gr.Markdown("## 📤 Upload & Settings")
                
                image_input = gr.Image(
                    type="pil",
                    label="Upload Food Image",
                    height=300
                )
                
                food_type = gr.Dropdown(
                    choices=["tomato", "apple", "mango", "potato"],
                    value="tomato",
                    label="Select Food Type",
                    info="Choose the type of food in your image"
                )
                
                classify_btn = gr.Button(
                    "🔍 Classify Quality",
                    variant="primary",
                    size="lg"
                )
                
                # Model info
                gr.Markdown("## 🤖 Model Status")
                model_info = gr.Markdown(get_model_info())
                
            with gr.Column(scale=2):
                # Results section
                gr.Markdown("## 📊 Results")
                
                result_text = gr.Markdown("Upload an image and click 'Classify Quality' to see results")
                
                with gr.Row():
                    confidence_plot = gr.BarPlot(
                        x="Category",
                        y="Probability",
                        title="Quality Confidence Scores",
                        height=300,
                        width=400
                    )
                
                # Detailed results (collapsible)
                with gr.Accordion("📋 Detailed Results", open=False):
                    detailed_info = gr.Code(
                        language="json",
                        label="Raw Classification Data"
                    )
        
        # Examples section
        gr.Markdown("## 📚 Examples")
        gr.Markdown("""
        **How to use:**
        1. Select the food type from the dropdown
        2. Upload a clear image of the food item
        3. Click 'Classify Quality' to get AI assessment
        
        **Supported foods:** Tomatoes, Apples, Mangoes, Potatoes
        
        **Quality categories:**
        - 🟢 **Good:** Fresh, high quality
        - 🟡 **Average:** Acceptable quality
        - 🔴 **Poor:** Low quality, may be spoiled
        """)
        
        # Event handlers
        classify_btn.click(
            fn=classify_food_quality,
            inputs=[image_input, food_type],
            outputs=[result_text, confidence_plot, detailed_info]
        )
        
        # Refresh model info periodically
        demo.load(fn=get_model_info, outputs=model_info)
    
    return demo

# Create and launch the interface
if __name__ == "__main__":
    print("🚀 Starting Food Quality Classifier Gradio App...")
    demo = create_interface()
    
    # Launch configuration
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,  # Default Hugging Face Spaces port
        share=False,
        debug=False
    )
