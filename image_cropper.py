import os
import csv
import io
import requests
from PIL import Image
from datetime import datetime

API_URL = "https://shelfscan-portal-backend-dev-1061052074258.us-central1.run.app/upload/image"
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ7XCJhZG1pbklkXCI6XCJjODM4MGE3NjZjNWZiZGQyMGRmZTdiMWEwZGFhZmMzMWU3MWRiMTdiMDJiOTY4MTNmZjczYTkyYmUwZWZhZWE4OjgyY2VjY2NjN2QyYTRhMmZlOGViM2Y1MWQ1MGQxMTVjXCIsXCJpZFwiOlwiYzQ4NjM3ZTQzZTA0NmE3N2VmZmQzODMyMDg1YTVlNjk6OWM5ODIxZjQ1NDA5MDkxNWQ0MDhlY2ZlZWIwNmFjNmRcIn0iLCJpYXQiOjE3NjgyMjIxOTksImV4cCI6MTc5OTc1ODE5OSwidHlwZSI6ImFjY2VzcyJ9.ExNanopwN65UVyrs2yc4qZkihv28yhjBeWQS2NjJYys"

INPUT_CSV = "combo_images_202601131148.csv"
OUTPUT_CSV = "combo_images_cropped_output.csv"

COMPRESSION_QUALITY = 85

TARGET_SIZE = 4000

def fetch_image(url):
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return Image.open(io.BytesIO(response.content))
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None


def crop_image(img, target_size):
    width, height = img.size
    
    to_remove_width = width - target_size
    to_remove_height = height - target_size
    
    left_crop = to_remove_width // 2
    right_crop = to_remove_width - left_crop
    
    top_crop = to_remove_height // 2
    bottom_crop = to_remove_height - top_crop
    
    print(f"  Pixel removal:")
    print(f"    Left:   {left_crop} px ({left_crop/width*100:.1f}%)")
    print(f"    Right:  {right_crop} px ({right_crop/width*100:.1f}%)")
    print(f"    Top:    {top_crop} px ({top_crop/height*100:.1f}%)")
    print(f"    Bottom: {bottom_crop} px ({bottom_crop/height*100:.1f}%)")
    
    cropped = img.crop((left_crop, top_crop, width - right_crop, height - bottom_crop))
    
    return cropped


def compress_image(img, quality=85):
    buffer = io.BytesIO()
    
    if img.mode == 'RGBA':
        img = img.convert('RGB')
    
    img.save(buffer, format='JPEG', quality=quality, optimize=True)
    buffer.seek(0)
    return buffer


def upload_image(image_buffer, filename):
    headers = {
        "Authorization": f"Bearer {TOKEN}"
    }
    
    files = {
        "image": (filename, image_buffer, "image/jpeg")
    }
    
    try:
        response = requests.post(API_URL, headers=headers, files=files, timeout=60)
        response.raise_for_status()
        data = response.json()
        print(f"Upload response: {data}")
        return data.get("url") or data.get("imageUrl") or data.get("data", {}).get("url")
    except Exception as e:
        print(f"Error uploading {filename}: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return None


def process_images():
    results = []
    
    with open(INPUT_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    active_rows = [row for row in rows if row.get('status', '').lower() == 'active']
    
    total = len(active_rows)
    print(f"Found {len(rows)} total images, {total} with status='active'")
    print(f"Target size: {TARGET_SIZE}x{TARGET_SIZE}")
    print(f"Crop: Center crop (equal removal from all sides)")
    print("=" * 60)
    
    for idx, row in enumerate(active_rows, 1):
        img_url = row['img_url']
        img_name = row['img_name']
        row_id = row['id']
        
        print(f"\n[{idx}/{total}] Processing: {img_name} (ID: {row_id})")
        
        img = fetch_image(img_url)
        if img is None:
            results.append({
                **row,
                'new_cropped_url': 'FETCH_ERROR',
                'new_compressed_url': 'FETCH_ERROR'
            })
            continue
        
        print(f"  Original size: {img.size}")
        
        cropped_img = crop_image(img, TARGET_SIZE)
        print(f"  Cropped size: {cropped_img.size}")
        
        cropped_buffer = compress_image(cropped_img, COMPRESSION_QUALITY)
        cropped_filename = f"cropped_{row_id}_{img_name.replace(' ', '_')}.jpg"
        
        print(f"  Uploading cropped image...")
        cropped_url = upload_image(cropped_buffer, cropped_filename)
        
        compressed_buffer = compress_image(cropped_img, COMPRESSION_QUALITY)
        compressed_filename = f"compressed_{row_id}_{img_name.replace(' ', '_')}.jpg"
        
        print(f"  Uploading compressed image...")
        compressed_url = upload_image(compressed_buffer, compressed_filename)
        
        results.append({
            **row,
            'new_cropped_url': cropped_url or 'UPLOAD_ERROR',
            'new_compressed_url': compressed_url or 'UPLOAD_ERROR'
        })
        
        print(f"  Cropped URL: {cropped_url}")
        print(f"  Compressed URL: {compressed_url}")
    
    fieldnames = list(active_rows[0].keys()) + ['new_cropped_url', 'new_compressed_url']
    
    with open(OUTPUT_CSV, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)
    
    print(f"\n{'='*60}")
    print(f"Processing complete! Results saved to: {OUTPUT_CSV}")
    print(f"Total processed: {total}")
    print(f"Successful: {sum(1 for r in results if r['new_cropped_url'] not in ['FETCH_ERROR', 'UPLOAD_ERROR'])}")
    print(f"Failed: {sum(1 for r in results if r['new_cropped_url'] in ['FETCH_ERROR', 'UPLOAD_ERROR'])}")


if __name__ == "__main__":
    process_images()
