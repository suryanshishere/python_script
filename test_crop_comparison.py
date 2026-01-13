from PIL import Image
import os

ORIGINAL_PATH = "test_original.png"
CROPPED_PATH = "test_cropped.png"

def compare_images():
    original = Image.open(ORIGINAL_PATH)
    cropped = Image.open(CROPPED_PATH)
    
    orig_width, orig_height = original.size
    crop_width, crop_height = cropped.size
    
    height_diff = orig_height - crop_height
    width_diff = orig_width - crop_width
    
    height_percent_removed = (height_diff / orig_height) * 100
    width_percent_removed = (width_diff / orig_width) * 100
    
    print("=" * 60)
    print("IMAGE CROP COMPARISON RESULTS")
    print("=" * 60)
    
    print(f"\n📷 ORIGINAL IMAGE:")
    print(f"   Width:  {orig_width} px")
    print(f"   Height: {orig_height} px")
    print(f"   Aspect Ratio: {orig_width/orig_height:.4f}")
    
    print(f"\n✂️  CROPPED IMAGE:")
    print(f"   Width:  {crop_width} px")
    print(f"   Height: {crop_height} px")
    print(f"   Aspect Ratio: {crop_width/crop_height:.4f}")
    
    print(f"\n📊 CROP ANALYSIS:")
    print(f"   Height removed: {height_diff} px ({height_percent_removed:.2f}%)")
    print(f"   Width removed:  {width_diff} px ({width_percent_removed:.2f}%)")
    
    print(f"\n📏 SIZE COMPARISON:")
    orig_size = os.path.getsize(ORIGINAL_PATH)
    crop_size = os.path.getsize(CROPPED_PATH)
    size_reduction = ((orig_size - crop_size) / orig_size) * 100
    print(f"   Original file size: {orig_size:,} bytes ({orig_size/1024:.2f} KB)")
    print(f"   Cropped file size:  {crop_size:,} bytes ({crop_size/1024:.2f} KB)")
    print(f"   Size reduction:     {size_reduction:.2f}%")
    
    print("\n" + "=" * 60)
    print("CROP CONFIGURATION IN image_cropper.py:")
    print(f"   CROP_PERCENT_FROM_TOP = 10")
    print(f"   Expected height removal: {orig_height * 0.10:.0f} px (10% of {orig_height})")
    print(f"   Actual height removal:   {height_diff} px ({height_percent_removed:.2f}%)")
    print("=" * 60)
    
    original.close()
    cropped.close()

if __name__ == "__main__":
    compare_images()
