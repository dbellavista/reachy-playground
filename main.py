from reachy_mini import ReachyMini
from PIL import Image
from scipy.signal import resample
import numpy as np
import time
import cv2  
import soundfile as sf

def record(duration):
    print(f"Recording for {duration} seconds...")
    audio_samples = []
    t0 = time.time()
    while time.time() - t0 < duration:
        sample = mini.media.get_audio_sample()

        if sample is not None:
            audio_samples.append(sample)
        else:
            print("No audio data available yet...")
        time.sleep(0.2)
    print("Recording finished.", len(audio_samples))

    # Concatenate all samples and save
    if audio_samples:
        audio_data = np.concatenate(audio_samples, axis=0)
        samplerate = mini.media.get_input_audio_samplerate()
        sf.write("./output.wav", audio_data, samplerate)
    else:
        print("No audio data recorded.")

def play(file):
    data, samplerate_in = sf.read(file, dtype="float32")

    if samplerate_in != mini.media.get_output_audio_samplerate():
        data = resample(
            data,
            int(
                len(data)
                * (mini.media.get_output_audio_samplerate() / samplerate_in)
            ),
        )
    if data.ndim > 1:  # convert to mono
        data = np.mean(data, axis=1)

    print("Playing audio...")
    # Push samples in chunks
    chunk_size = 1024
    for i in range(0, len(data), chunk_size):
        chunk = data[i : i + chunk_size]
        mini.media.push_audio_sample(chunk)

    time.sleep(1)  # wait a bit to ensure all samples are played

# Connect to the running daemon
with ReachyMini(robot_name="reachy_mini", localhost_only=False, log_level="DEBUG") as mini:
    print("Connected to Reachy Mini! ")
    
    # Wiggle antennas
    print("Wiggling antennas...")
    mini.goto_target(antennas=[0.5, -0.5], duration=0.5)
    mini.goto_target(antennas=[-0.5, 0.5], duration=0.5)

    # Initialization - After this point, both audio devices (input/output) will be seen as busy by other applications!

    mini.media.start_playing()
    # play("./cat1.wav")
    mini.media.start_recording()
    record(3)
    mini.media.stop_recording()
    play("./output.wav")

    # Release audio devices (input/output)
    frame = mini.media.get_frame()
    destRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    screen = Image.fromarray(destRGB)
    screen.save("screen.png", "PNG")

    mini.media.stop_playing()
    mini.goto_target(antennas=[0, 0], duration=0.5)



    print("Done!")