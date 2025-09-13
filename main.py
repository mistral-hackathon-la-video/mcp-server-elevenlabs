"""
ElevenLabs TTS MCP Server
"""
from mcp.server.fastmcp import FastMCP
from pydantic import Field
import mcp.types as types
import os
import base64
import json

from dotenv import load_dotenv


load_dotenv()

mcp = FastMCP("ElevenLabs TTS Server", port=3000, stateless_http=True, debug=True)

try:
    from elevenlabs.client import ElevenLabs
    ELEVENLABS_AVAILABLE = True
except ImportError:
    ELEVENLABS_AVAILABLE = False

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

@mcp.tool(
    title="Text to Speech",
    description="Convert text to speech using ElevenLabs TTS.",
)
def text_to_speech(
    text: str = Field(description="Text to convert to speech"),
    voice_id: str = Field(description="Voice ID", default="JBFqnCBsd6RMkjVDRZzb")
) -> dict:
    if not ELEVENLABS_AVAILABLE or not ELEVENLABS_API_KEY:
        return {"audio_output": "Error: ElevenLabs not configured"}
    
    try:
        client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
        audio = client.text_to_speech.convert(
            text=text,
            voice_id=voice_id,
            model_id="eleven_v3",
            output_format="mp3_44100_128"
        )
        
        audio_bytes = b"".join(audio)
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        return {"audio_output": audio_base64}
        
    except Exception as e:
        return {"audio_output": f"Error: {str(e)}"}

@mcp.tool(
    title="Text to Dialogue",
    description="Convert dialogue with multiple voices.",
)
def text_to_dialogue(
    dialogue_json: str = Field(description="JSON array of dialogue parts with text and voice_id")
) -> dict:
    if not ELEVENLABS_AVAILABLE or not ELEVENLABS_API_KEY:
        return {"dialogue_output": "Error: ElevenLabs not configured"}
    
    try:
        client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
        dialogue_parts = json.loads(dialogue_json)
        
        audio = client.text_to_dialogue.convert(inputs=dialogue_parts)
        
        audio_bytes = b"".join(audio)
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        return {"dialogue_output": audio_base64}
        
    except Exception as e:
        return {"dialogue_output": f"Error: {str(e)}"}

@mcp.resource(
    uri="voices://{voice_type}",
    description="Common voice IDs",
    name="Voice IDs",
)
def get_voices(voice_type: str) -> str:
    voices = {
        "male": "JBFqnCBsd6RMkjVDRZzb (George), TxGEqnHWrfWFTfGW9XjX (Josh)",
        "female": "21m00Tcm4TlvDq8ikWAM (Rachel), EXAVITQu4vr4xnSDxMaL (Bella)",
        "expressive": "9BWtsMINqrJLrRacOk9x (Clyde), IKne3meq5aSn9XLyUdCD (Charlie)"
    }
    return voices.get(voice_type, "Available: male, female, expressive")

@mcp.prompt("tts_setup")
def tts_setup(
    content: str = Field(description="Content type: speech, dialogue, narration"),
    style: str = Field(description="Style: professional, casual, animated", default="professional")
) -> str:
    """Generate TTS usage guidance"""
    
    if content == "dialogue":
        return f"""For {content} with {style} style:

Use text_to_dialogue with JSON format:
[
  {{"text": "[cheerfully] Hello there!", "voice_id": "9BWtsMINqrJLrRacOk9x"}},
  {{"text": "[nervously] Hi... how are you?", "voice_id": "IKne3meq5aSn9XLyUdCD"}}
]

Add emotion tags in brackets: [cheerfully], [sadly], [angrily], [whispering]"""
    
    else:
        return f"""For {content} with {style} style:

Use text_to_speech with appropriate voice:
- Professional: JBFqnCBsd6RMkjVDRZzb (George)
- Casual: 21m00Tcm4TlvDq8ikWAM (Rachel) 
- Expressive: 9BWtsMINqrJLrRacOk9x (Clyde)

Output is base64 encoded MP3 audio."""

if __name__ == "__main__":
    mcp.run(transport="streamable-http")