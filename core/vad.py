import torch
import numpy as np

# load model once when this file is imported
print("Loading VAD model...")
vad_model, _ = torch.hub.load(
    repo_or_dir='snakers4/silero-vad',
    model='silero_vad',
    force_reload=False,
    trust_repo=True
)
print("VAD ready!")

SAMPLE_RATE = 16000
CHUNK_SIZE = 512

def is_speech(audio_chunk: np.ndarray) -> bool:
    tensor = torch.from_numpy(audio_chunk).float()
    confidence = vad_model(tensor, SAMPLE_RATE).item()
    return confidence > 0.5