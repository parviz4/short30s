# main.py
import os
import requests
from persianttsfarsi.persianttsfarsi import PersianTTS
import sys
import time

# --- INSTRUCTIONS ---
# 1. Install required libraries:
#    pip install -r requirements.txt
#
# 2. Set the following environment variables with your API keys:
#    - SYNTHESIA_API_KEY: Your API key from Synthesia for video generation.
#    - AZURE_SUBSCRIPTION_KEY: Your subscription key for Azure Cognitive Services.
#    - AZURE_REGION: The region for your Azure service (e.g., 'westus').
#
# 3. Create a video template in your Synthesia account and get its ID.
#
# 4. Run the script:
#    python main.py
# --------------------

def get_api_keys():
    """Fetches and validates the required API keys from environment variables."""
    synthesia_api_key = os.environ.get("SYNTHESIA_API_KEY")
    azure_sub_key = os.environ.get("AZURE_SUBSCRIPTION_KEY")
    azure_region = os.environ.get("AZURE_REGION")

    if not all([synthesia_api_key, azure_sub_key, azure_region]):
        print("Error: One or more required environment variables are not set.")
        print("Please set SYNTHESIA_API_KEY, AZURE_SUBSCRIPTION_KEY, and AZURE_REGION.")
        sys.exit(1)
        
    return synthesia_api_key, azure_sub_key, azure_region

def generate_synthesia_video(api_key, template_id, title, script_text):
    """
    Generates a video from a template using the Synthesia API.
    """
    print("\nStarting video generation with Synthesia...")
    
    create_url = f"https://api.synthesia.io/v2/videos/fromTemplate"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "templateId": template_id,
        "templateData": {
            # Assumes the template has a field named 'script'
            "script": script_text 
        },
        "title": title,
        "test": True # Use test=False for actual video generation
    }

    try:
        response = requests.post(create_url, headers=headers, json=payload)
        response.raise_for_status()  # Raises an exception for bad status codes
        
        video_id = response.json().get("id")
        print(f"Video creation initiated successfully! Video ID: {video_id}")
        
        # Polling to check video status (simple implementation)
        # In a real application, you would use webhooks.
        retrieve_url = f"https://api.synthesia.io/v2/videos/{video_id}"
        while True:
            status_response = requests.get(retrieve_url, headers=headers)
            status_response.raise_for_status()
            video_status = status_response.json().get("status")
            
            print(f"Current video status: {video_status}")
            
            if video_status == "complete":
                video_url = status_response.json().get("download")
                print(f"Video is complete! Download it here: {video_url}")
                return video_url
            elif video_status in ["in_progress", "pending"]:
                time.sleep(10) # Wait for 10 seconds before checking again
            else:
                print(f"Video generation failed with status: {video_status}")
                return None
                
    except requests.exceptions.RequestException as e:
        print(f"An error occurred with the Synthesia API: {e}")
        if e.response:
            print(f"Response body: {e.response.text}")
        return None

def generate_audio(sub_key, region, text, output_filename="persian_voiceover.wav"):
    """
    Generates a high-quality Persian audio file from text using PersianTTS (Azure).
    """
    print("\nStarting audio generation...")
    try:
        tts = PersianTTS(sub_key, region)
        tts.set_voice("fa-IR-DilaraNeural")
        
        success = tts.text_to_speech(text, output_filename)
        if success:
            print(f"Audio file '{output_filename}' generated successfully.")
            return output_filename
        else:
            print("Failed to generate audio file.")
            return None
    except Exception as e:
        print(f"An error occurred during audio generation: {e}")
        return None

def main():
    """
    Main function to run the video and audio generation application.
    """
    print("--- Professional Video and Audio Generation ---")
    
    synthesia_api_key, azure_sub_key, azure_region = get_api_keys()
    
    user_input = input("Please enter the simple Persian text for your video: ")
    template_id = input("Please enter your Synthesia Template ID: ")
    video_title = "My AI-Generated Video"

    # 1. Generate video with Synthesia (using the input text as the script)
    generate_synthesia_video(synthesia_api_key, template_id, video_title, user_input)
    
    # 2. Generate a separate, high-quality audio file
    generate_audio(azure_sub_key, azure_region, user_input)
    
    print("\n--- Process Complete ---")

if __name__ == "__main__":
    main()
