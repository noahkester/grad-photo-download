import subprocess
import sys
import requests

def install(package):
    """Install a package using pip."""
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    
try:
    from PIL import Image
except ImportError:
    print("Pillow module not found, installing...")
    install("pillow")

# These are part of the Python Standard Library
from io import BytesIO
from urllib.parse import urlparse, parse_qs

def extract_params(url):
    """Extract parameters from the given URL."""
    parsed_url = urlparse(url)
    params = parse_qs(parsed_url.query)
    return {
        'O': params['O'][0],
        'R': params['R'][0],
        'F': params['F'][0],
        'A': params.get('A', [None])[0]  # 'A' might not always be present
    }

def fetch_fragment(x, y, params):
    """Fetches a high-quality fragment centered at (x, y)."""
    url = f"http://magnifier.flashphotography.com/MagnifyRender.ashx?X={x}&Y={y}&O={params['O']}&R={params['R']}&F={params['F']}&A={params['A']}"
    response = requests.get(url)
    fragment = Image.open(BytesIO(response.content))
    
    # Crop the 115x115 inner part of the fragment
    inner_fragment = fragment.crop((inner_start_x, inner_start_y, inner_start_x + inner_width, inner_start_y + inner_height))
    return inner_fragment

if __name__ == "__main__":
    if len(sys.argv) != 1:
        print("Usage: python3 download_photos.py")
        sys.exit(1)

    api_url = input("Enter the high-quality photo fragment URL: ")

    # User-specified full image dimensions
    full_image_width = 1000
    full_image_height = 1000

    # Extract parameters from the URL
    params = extract_params(api_url)

    # Constants for the fragment size and inner part extraction
    fragment_size = 188
    inner_width = 115
    inner_height = 115
    inner_start_x = (fragment_size - inner_width) // 2
    inner_start_y = (fragment_size - inner_height) // 2

    # Calculate the number of fragments needed
    num_fragments_x = (full_image_width + inner_width - 1) // inner_width
    num_fragments_y = (full_image_height + inner_height - 1) // inner_height

    # Initialize the full image
    full_image = Image.new('RGB', (num_fragments_x * inner_width, num_fragments_y * inner_height))

    # Loop through each fragment and stitch the full image together
    for i in range(num_fragments_x):
        for j in range(num_fragments_y):
            x_center = i * inner_width + inner_width // 2
            y_center = j * inner_height + inner_height // 2
            fragment = fetch_fragment(x_center, y_center, params)
            full_image.paste(fragment, (i * inner_width, j * inner_height))

    # Crop the full image to the actual size
    full_image = full_image.crop((0, 0, full_image_width, full_image_height))

    # Save the reconstructed image
    full_image.save(f"reconstructed_image_{params['F']}.jpg")

    print(f"Image reconstruction complete. Saved as 'reconstructed_image_{params['F']}.jpg'.")