import os
import requests
from urllib.parse import urlparse
import uuid
import hashlib

def safe_filename(url, content):
    """
    Generate a unique filename from the URL or image hash.
    """
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    
    if not filename:  # if URL doesn't end with a file
        # Use a hash of the content to generate a filename
        filename = f"image_{uuid.uuid4().hex}.jpg"
    
    return filename


def fetch_images():
    # Prompt user for multiple URLs (comma-separated)
    urls = input("Enter image URLs (separate with commas): ").strip().split(",")

    # Create directory if it doesn't exist
    folder = "Fetched_Images"
    os.makedirs(folder, exist_ok=True)

    # Keep track of downloaded file hashes to avoid duplicates
    downloaded_hashes = set()

    for url in urls:
        url = url.strip()
        if not url:
            continue

        try:
            # Fetch the image with error handling
            response = requests.get(url, timeout=10)
            response.raise_for_status()  # Raise HTTPError for bad responses

            # ✅ Precaution: Check content type header
            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                print(f"⚠️ Skipped (Not an image): {url}")
                continue

            # ✅ Prevent duplicates (check file hash)
            file_hash = hashlib.md5(response.content).hexdigest()
            if file_hash in downloaded_hashes:
                print(f"⚠️ Skipped (Duplicate detected): {url}")
                continue
            downloaded_hashes.add(file_hash)

            # Generate filename safely
            filename = safe_filename(url, response.content)
            filepath = os.path.join(folder, filename)

            # Save the image in binary mode
            with open(filepath, "wb") as f:
                f.write(response.content)

            print(f"✅ Saved: {filepath}")

        except requests.exceptions.MissingSchema:
            print(f"⚠️ Invalid URL: {url}")
        except requests.exceptions.HTTPError as http_err:
            print(f"⚠️ HTTP error for {url}: {http_err}")
        except requests.exceptions.ConnectionError:
            print(f"⚠️ Connection error for {url}")
        except requests.exceptions.Timeout:
            print(f"⚠️ Timeout for {url}")
        except Exception as err:
            print(f"⚠️ Error for {url}: {err}")


if __name__ == "__main__":
    fetch_images()
