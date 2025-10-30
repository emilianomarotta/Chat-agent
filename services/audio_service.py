import base64
import os
import tempfile
import logging
from faster_whisper import WhisperModel
from api.models.message import AudioInput

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

_whisper_model = None

# TODO: @rchiarino - revise unmanaged semaphores usages in faster-whisper
def get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        _whisper_model = WhisperModel("medium", device="auto", compute_type="int8")
    return _whisper_model

async def transcribe_audio(audio_input: AudioInput) -> str:
    audio_data = base64.b64decode(audio_input.base64)
    
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_audio_file:
        temp_audio_file.write(audio_data)
        temp_audio_path = temp_audio_file.name

        try:
            whisper_model = get_whisper_model()
            segments, info = whisper_model.transcribe(temp_audio_path)
            
            logger.info("Detected language '%s' with probability %f" % (info.language, info.language_probability))

            transcribed_text = "".join([segment.text for segment in segments]).strip()

            logger.info(f"Transcription result: {transcribed_text}")

            if not transcribed_text:
                raise ValueError("Transcription failed or returned empty text.")
            
            return transcribed_text
            
        finally:
            os.unlink(temp_audio_path)