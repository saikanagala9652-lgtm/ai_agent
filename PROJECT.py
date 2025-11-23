import os
import logging
import pyaudio
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs
from elevenlabs.conversational_ai.conversation import Conversation
from elevenlabs.conversational_ai.default_audio_interface import DefaultAudioInterface
from elevenlabs.types import ConversationConfig
from elevenlabs.core.api_error import ApiError

# -------------------------------
# Load environment variables
# -------------------------------
load_dotenv("a.env")

AGENT_ID = os.getenv("AGENT_ID")
API_KEY = os.getenv("API_KEY")

if not AGENT_ID or not API_KEY:
    raise ValueError("❌ AGENT_ID or API_KEY not found in a.env file.")

print("✅ Loaded credentials successfully:")
print("AGENT_ID:", AGENT_ID)
print("API_KEY:", API_KEY[:8] + "********")  # Partial print for security

# -------------------------------
# Define conversation context
# -------------------------------
user_name = "master"
schedule = "institute class in sssit at 10:00; UI class at 18:00;"
prompt = f"You are a alexa. Your interlocutor has the following schedule: {schedule}"
first_message = f"Hello {user_name}, how can I help you today?"

conversation_override = {
    "agent": {
        "prompt": {"prompt": prompt},
        "first_message": first_message,
    },
}

# -------------------------------
# Configure Conversation
# -------------------------------
config = ConversationConfig(
    conversation_config_override=conversation_override,
    extra_body={},
    dynamic_variables={},
    user_id=None  # ✅ Fixes AttributeError issue
)

# -------------------------------
# Define callback functions
# -------------------------------
def print_agent_response(response):
    print(f"\n🤖 Agent: {response}")

def print_interrupted_response(original, corrected):
    print(f"\n⚠️ Agent interrupted. Partial response: {corrected}")

def print_user_transcript(transcript):
    print(f"\n🧑 User: {transcript}")

# -------------------------------
# Initialize ElevenLabs client
# -------------------------------
client = ElevenLabs(api_key=API_KEY)

# -------------------------------
# Create Conversation object
# -------------------------------
conversation = Conversation(
    client=client,
    agent_id=AGENT_ID,
    config=config,
    requires_auth=True,
    audio_interface=DefaultAudioInterface(),
    callback_agent_response=print_agent_response,
    callback_agent_response_correction=print_interrupted_response,
    callback_user_transcript=print_user_transcript,
)

# -------------------------------
# Start Conversation session
# -------------------------------
try:
    print("\n🎤 Starting conversation session... (Press Ctrl+C to stop)")
    conversation.start_session()
except ApiError as e:
    print("\n❌ API Error:", e)
    print("➡️ Check if your API key has the 'convai_write' permission or if 'Restrict key' is off.")
except KeyboardInterrupt:
    print("\n🛑 Conversation stopped by user.")
except Exception as e:
    print("\n⚠️ Unexpected error:", e)
