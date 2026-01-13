import io
import requests
from PIL import Image

TEST_URL = "https://storage.googleapis.com/shelfex-cdn/automation-activation/16/comboImages/originalImage/2a1a98.png"

TARGET_SIZE = 4000

def fetch_image(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return Image.open(io.BytesIO(response.content))

def crop_image(img, target_size):
    width, height = img.size
    
    to_remove_width = width - target_size
    to_remove_height = height - target_size
    
    left_crop = to_remove_width // 2
    right_crop = to_remove_width - left_crop
    
    top_crop = to_remove_height // 2
    bottom_crop = to_remove_height - top_crop
    
    print(f"\nPixel removal:")
    print(f"  Left:   {left_crop} px ({left_crop/width*100:.1f}%)")
    print(f"  Right:  {right_crop} px ({right_crop/width*100:.1f}%)")
    print(f"  Top:    {top_crop} px ({top_crop/height*100:.1f}%)")
    print(f"  Bottom: {bottom_crop} px ({bottom_crop/height*100:.1f}%)")
    
    cropped = img.crop((left_crop, top_crop, width - right_crop, height - bottom_crop))
    
    return cropped

def main():
    print("Fetching image...")
    original = fetch_image(TEST_URL)
    print(f"Original size: {original.size}")
    
    original.save("test_original.png")
    print("Saved: test_original.png")
    
    print(f"\nTarget size: {TARGET_SIZE} x {TARGET_SIZE}")
    
    cropped = crop_image(original, TARGET_SIZE)
    print(f"\nFinal cropped size: {cropped.size}")
    
    cropped.save("test_cropped.png")
    print("Saved: test_cropped.png")
    
    print("\n" + "=" * 50)
    print("COMPARISON:")
    print(f"  Original: {original.size[0]}x{original.size[1]} px")
    print(f"  Cropped:  {cropped.size[0]}x{cropped.size[1]} px")
    print(f"  Aspect ratio: {cropped.size[0]/cropped.size[1]:.4f}")
    print("=" * 50)

if __name__ == "__main__":
    main()
