from googleapiclient.discovery import build
from dotenv import load_dotenv
import pandas as pd
import os
import time

# Load environment variables
load_dotenv()

# Get API key
API_KEY = os.getenv("YOUTUBE_API_KEY")

# Build YouTube API connection
youtube = build(
    "youtube",
    "v3",
    developerKey=API_KEY
)

# Search topics
queries = [
    "Marvel",
    "DC Comics",
    "Anime",
    "Gaming",
    "Marvel Rivals",
    "Ben 10"
]

# Store all videos
all_videos = []

# Loop through each topic
for query in queries:

    print(f"\nCollecting data for: {query}")

    next_page_token = None

    # 2 pages × 50 results = ~100 videos per topic
    for _ in range(1):

        request = youtube.search().list(
            part="snippet",
            q=query,
            type="video",
            maxResults=50,
            pageToken=next_page_token
        )

        response = request.execute()

        # Loop through API response
        for item in response["items"]:

            # Skip if videoId doesn't exist
            if "videoId" not in item["id"]:
                continue

            video_data = {
                "video_id": item["id"].get("videoId"),
                "title": item["snippet"]["title"],
                "channel_name": item["snippet"]["channelTitle"],
                "publish_date": item["snippet"]["publishedAt"],
                "search_topic": query
            }

            all_videos.append(video_data)

        # Pagination token
        next_page_token = response.get("nextPageToken")

        # Small delay to avoid API spam
        time.sleep(3)

# Convert to DataFrame
df = pd.DataFrame(all_videos)

# Remove duplicates
df.drop_duplicates(subset="video_id", inplace=True)

# Create folder if not exists
os.makedirs("data/raw", exist_ok=True)

# Save CSV
output_path = "data/raw/youtube_raw_data.csv"

df.to_csv(output_path, index=False)

# Output
print("\n==============================")
print("Data Collection Completed")
print("==============================")
print(f"Total videos collected: {len(df)}")
print(f"Dataset saved to: {output_path}")

print("\nSample Data:")
print(df.head())