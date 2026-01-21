"""Image generation utilities for destination preview images using Google Imagen.

This module provides functions to generate destination preview images
using Google's Imagen model.
"""

import os
from google import genai
from typing import Optional
import base64


def generate_destination_image(destination: str, style: str = "photorealistic") -> Optional[bytes]:
    """Generate a destination preview image using Google Imagen.
    
    Args:
        destination: Travel destination name
        style: Image style (photorealistic, artistic, etc.)
        
    Returns:
        Image bytes if successful, None otherwise
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY not found")
        return None
    
    client = genai.Client(api_key=api_key)
    
    # Create a descriptive prompt for the destination
    prompt = f"A beautiful, {style} photograph of {destination}, showing iconic landmarks and scenery, travel photography style, high quality, vibrant colors, clear sky"
    
    try:
        # Generate image using Imagen
        response = client.models.generate_images(
            model='models/imagen-4.0-fast-generate-001',
            prompt=prompt,
            number_of_images=1,
            aspect_ratio="16:9",
            safety_filter_level="block_some",
            person_generation="allow_adult"
        )
        
        # Get the first generated image
        if response.generated_images:
            image_data = response.generated_images[0].image.image_bytes
            return image_data
        else:
            print("No images generated")
            return None
            
    except Exception as e:
        print(f"Error generating image: {str(e)}")
        return None


def save_image_to_file(image_bytes: bytes, filename: str) -> bool:
    """Save image bytes to a file.
    
    Args:
        image_bytes: Image data as bytes
        filename: Output filename
        
    Returns:
        True if successful, False otherwise
    """
    try:
        with open(filename, 'wb') as f:
            f.write(image_bytes)
        return True
    except Exception as e:
        print(f"Error saving image: {str(e)}")
        return False
