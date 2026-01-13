import io
import requests
from PIL import Image

TEST_IMAGE_URL = "https://storage.googleapis.com/shelfex-cdn/automation-activation/16/comboImages/originalImage/2a1a98.png"
OUTPUT_ORIGINAL = "test_original.png"
OUTPUT_CROPPED = "test_cropped.png"

CROP_PERCENT_FROM_TOP = 10


def fetch_image(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return Image.open(io.BytesIO(response.content))


def crop_from_top(img, percent):
    width, height = img.size
    crop_pixels = int(height * (percent / 100))
    cropped = img.crop((0, crop_pixels, width, height))
    return cropped


def main():
    print(f"Fetching test image...")
    img = fetch_image(TEST_IMAGE_URL)
    print(f"Original size: {img.size[0]}x{img.size[1]}")
    
    img.save(OUTPUT_ORIGINAL)
    print(f"Saved original: {OUTPUT_ORIGINAL}")
    
    print(f"\nCropping {CROP_PERCENT_FROM_TOP}% from top...")
    cropped = crop_from_top(img, CROP_PERCENT_FROM_TOP)
    print(f"Cropped size: {cropped.size[0]}x{cropped.size[1]}")
    
    cropped.save(OUTPUT_CROPPED)
    print(f"Saved cropped: {OUTPUT_CROPPED}")
    
    print(f"\n{'='*50}")
    print(f"Check both files to verify the crop is correct:")
    print(f"  - {OUTPUT_ORIGINAL}")
    print(f"  - {OUTPUT_CROPPED}")
    print(f"\nAdjust CROP_PERCENT_FROM_TOP in this file if needed.")


if __name__ == "__main__":
    main()
