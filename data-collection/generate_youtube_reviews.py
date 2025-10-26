from googleapiclient.discovery import build
from PIL import Image, ImageDraw, ImageFont
import emoji
import html
import os
import re


# 1. Configure the YouTube API
API_KEY = "AIzaSyD1qC7THko1LYupYeYRGTp7w5bnnGGTO4E"  # Replace with your API key
VIDEO_ID = "gbH-A_YtyQM"  # Replace with the YouTube video ID

youtube = build('youtube', 'v3', developerKey=API_KEY)

def get_comments(video_id, max_results=100, max_comments=5000):
    comments = []
    next_page_token = None
    while True:
        response = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=max_results,
            pageToken=next_page_token,
            order="relevance"  # Sort by relevance
        ).execute()
        comments += [item['snippet']['topLevelComment']['snippet']['textDisplay'] for item in response['items']]

        print(len(comments))
        
        if(len(comments) > max_comments):
            comments = comments[:max_comments]
            break
        next_page_token = response.get('nextPageToken')
        if not next_page_token:
            break
    return comments

# 2. Generate images from comments
def text_to_image(text, output_path, font_path="arial.ttf", padding=20,max_width=1200):
    # Create a temporary image to measure the text
    dummy_img = Image.new('RGB', (1, 1))
    draw = ImageDraw.Draw(dummy_img)

    # Set the font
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

    # Calculate the final image dimensions based on wrapped text
    bbox = draw.textbbox((0, 0), wrapped_text, font=font)
    final_text_width = bbox[2] - bbox[0]
    final_text_height = bbox[3] - bbox[1]

    # Add padding
    img_width = final_text_width + 2 * padding
    img_height = final_text_height + 2 * padding

    # Create the final image at the correct size
    img = Image.new('RGB', (img_width, img_height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img) # Re-create the draw object for the new, correctly-sized image

    draw.multiline_text((padding, padding), wrapped_text, font=font, fill=(0, 0, 0))
    img.save(output_path)

def contains_emoji(s):
    return bool(emoji.emoji_list(s))

if __name__ == '__main__':
    images_folder = 'images'
    os.makedirs(images_folder, exist_ok=True)
    comments = get_comments(VIDEO_ID)
    filtered_count = 0
    # Find existing image files to not overwrite the existing ones
    existing_images = [f for f in os.listdir(images_folder) if f.endswith('.png')]
    next_index = 0
    if existing_images:
        # Extract existing indices
        indices = [int(re.search(r'review_(\d+)', f).group(1)) for f in existing_images if re.search(r'review_(\d+)', f)]
        if indices:
            next_index = max(indices) + 1
    for i, comment in enumerate(comments):
        cleaned_comment = html.unescape(comment)

        cleaned_comment = cleaned_comment.replace('<br>', '\n')

        cleaned_comment = re.sub(r'<a [^>]+>(.*?)</a>', r'\1', cleaned_comment)

        if contains_emoji(cleaned_comment):
            continue
        img_idx = next_index + filtered_count

        text_to_image(cleaned_comment, f'{images_folder}/review_{img_idx:03d}.png')
        
        with open(f'{images_folder}/review_{img_idx:03d}.txt', 'w', encoding='utf-8') as f:
            f.write(cleaned_comment)
        filtered_count += 1
    print(f'{filtered_count} reviews extracted and added to the images folder (without emojis).')
    print(f'{len(comments)} reviews extracted in total.')
