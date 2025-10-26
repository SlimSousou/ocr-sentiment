from deep_translator import GoogleTranslator
from PIL import Image, ImageDraw, ImageFont
import re
import os

# Function to generate an image from text
def text_to_image(text, output_path, font_path="arial.ttf", padding=20, max_width=1200):
    dummy_img = Image.new('RGB', (1, 1))
    draw = ImageDraw.Draw(dummy_img)
    try:
        font = ImageFont.truetype(font_path, 20)
    except:
        font = ImageFont.load_default()
    words = text.split(' ')
    wrapped_lines = []
    current_line = ""
    for word in words:
        test_line = f"{current_line} {word}".strip()
        bbox = draw.textbbox((0, 0), test_line, font=font)
        text_width, text_height = bbox[2] - bbox[0], bbox[3] - bbox[1]
        if text_width > max_width and current_line:
            wrapped_lines.append(current_line)
            current_line = word
        else:
            current_line = test_line

    wrapped_lines.append(current_line)
    wrapped_text = "\n".join(wrapped_lines)
    bbox = draw.textbbox((0, 0), wrapped_text, font=font)
    final_text_width = bbox[2] - bbox[0]
    final_text_height = bbox[3] - bbox[1]
    img_width = final_text_width + 2 * padding
    img_height = final_text_height + 2 * padding

    img = Image.new('RGB', (img_width, img_height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw.multiline_text((padding, padding), wrapped_text, font=font, fill=(0, 0, 0))
    img.save(output_path)

if __name__ == '__main__':
    images_folder = 'images'
    images_fr_folder = 'images_fr'
    os.makedirs(images_fr_folder, exist_ok=True)
    txt_files = [f for f in os.listdir(images_folder) if f.endswith('.txt')]

    for fname in txt_files:
        with open(os.path.join(images_folder, fname), 'r', encoding='utf-8') as fin:
            english_text = fin.read().strip()
        # Filter files containing only numeric values
        if english_text.isnumeric():
            continue
        try:
            french_text = GoogleTranslator(source='en', target='fr').translate(english_text)
        except Exception as e:
            print(f"Error translating {fname}: {e}")
            continue
        idx = re.search(r'review_(\d+)', fname)
        if idx:
            idx_str = idx.group(1)
        else:
            idx_str = fname.split('.')[0]
        # Generate the image and French text
        text_to_image(french_text, f'{images_fr_folder}/review_{int(idx_str):03d}_fr.png')
        with open(f'{images_fr_folder}/review_{int(idx_str):03d}_fr.txt', 'w', encoding='utf-8') as fout:
            fout.write(french_text)

    print(f"Translation and image generation completed for {len(txt_files)} reviews.")
