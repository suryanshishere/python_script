import os
import io
import csv
import requests
from PIL import Image

INPUT_CSV = "combo_images_202601131148.csv"
OUTPUT_FOLDER = "preview_crops"

TARGET_SIZE = 4674
TOP_RATIO = 0.40
BOTTOM_RATIO = 0.60

def fetch_image(url):
    try:
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        return Image.open(io.BytesIO(response.content))
    except Exception as e:
        print(f"  ERROR fetching: {e}")
        return None


def crop_image(img, target_size):
    width, height = img.size
    
    to_remove_width = width - target_size
    to_remove_height = height - target_size
    
    left_crop = to_remove_width
    right_crop = 0
    
    top_crop = int(to_remove_height * TOP_RATIO)
    bottom_crop = to_remove_height - top_crop
    
    cropped = img.crop((left_crop, top_crop, width - right_crop, height - bottom_crop))
    
    return cropped


def sanitize_filename(name):
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    return name[:50]


def main():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    original_folder = os.path.join(OUTPUT_FOLDER, "original")
    cropped_folder = os.path.join(OUTPUT_FOLDER, "cropped")
    os.makedirs(original_folder, exist_ok=True)
    os.makedirs(cropped_folder, exist_ok=True)
    
    with open(INPUT_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    active_rows = [row for row in rows if row.get('status', '').lower() == 'active']
    
    total = len(active_rows)
    print(f"Found {len(rows)} total images, {total} with status='active'")
    print(f"Saving to: {OUTPUT_FOLDER}/")
    print(f"Target size: {TARGET_SIZE}x{TARGET_SIZE}")
    print(f"Crop: Left=all, Top={TOP_RATIO*100:.0f}%, Bottom={BOTTOM_RATIO*100:.0f}%, Right=0")
    print("=" * 60)
    
    success = 0
    failed = 0
    
    for idx, row in enumerate(active_rows, 1):
        img_url = row['img_url']
        img_name = sanitize_filename(row['img_name'])
        row_id = row['id']
        
        ext = img_url.split('.')[-1].split('?')[0]
        if ext not in ['png', 'jpg', 'jpeg', 'webp']:
            ext = 'png'
        
        filename = f"{idx:03d}_{row_id}_{img_name}.{ext}"
        
        print(f"[{idx}/{total}] {img_name} (ID: {row_id})")
        
        img = fetch_image(img_url)
        if img is None:
            failed += 1
            continue
        
        original_path = os.path.join(original_folder, filename)
        img.save(original_path)
        
        cropped = crop_image(img, TARGET_SIZE)
        cropped_path = os.path.join(cropped_folder, filename)
        cropped.save(cropped_path)
        
        print(f"  Original: {img.size[0]}x{img.size[1]} -> Cropped: {cropped.size[0]}x{cropped.size[1]}")
        success += 1
    
    print("\n" + "=" * 60)
    print(f"COMPLETE!")
    print(f"Success: {success}")
    print(f"Failed: {failed}")
    print(f"\nCheck the folders:")
    print(f"  Original images: {original_folder}/")
    print(f"  Cropped images:  {cropped_folder}/")
    print(f"\nIf crop looks good, run image_cropper.py to upload all.")


if __name__ == "__main__":
    main()
