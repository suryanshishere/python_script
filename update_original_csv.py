import csv

ORIGINAL_CSV = "combo_images_202601131148.csv"
CROPPED_CSV = "combo_images_cropped_output.csv"
OUTPUT_CSV = "combo_images_updated.csv"

with open(CROPPED_CSV, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    cropped_data = {row['id']: row for row in reader}

with open(ORIGINAL_CSV, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    rows = list(reader)

updated_count = 0
for row in rows:
    row_id = row['id']
    if row_id in cropped_data:
        row['img_url'] = cropped_data[row_id]['new_cropped_url']
        row['compress_img_url'] = cropped_data[row_id]['new_compressed_url']
        updated_count += 1

with open(OUTPUT_CSV, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Updated {updated_count} rows")
print(f"Output saved to: {OUTPUT_CSV}")
