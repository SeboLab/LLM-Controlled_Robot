from rev_ai.streamingclient import RevAiStreamingClient
from rev_ai.models import MediaConfig
import google.generativeai as genai
import openai
import os, json, ffmpeg, requests, socket, sys, time
from mutagen.mp3 import MP3
from datetime import datetime
from time import sleep
import base64
import re
import threading
import csv
from datetime import datetime
import logging
from dotenv import load_dotenv
import random
import queue
import array

# Setup .env
load_dotenv()

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Python-SDK'))
from mistyPy.Robot import Robot
from mistyPy.Events import Events

custom_actions = {
    "hand_raising": "IMAGE:e_Admiration.jpg; LED:255,255,255; HEAD:0,0,0,1000; ARMS:90,90,100,100; PAUSE:500; ARMS:-80,90,100,100;",
    "anger":"IMAGE:eyes_anger.jpg;LED-PATTERN:0,0,0,255,17,0,896,breathe;HEAD:0,-5,0,90;ARMS:-10,5,90;",
    "annoyance": "IMAGE:eyes_annoyed.jpg;LED-PATTERN:0,0,0,255,26,0,793,breathe;HEAD:0,0,0,90;ARMS:90,90,90;",
    "apprehension":"IMAGE:eyes_apprehension.jpg;LED-PATTERN:0,0,0,0,64,255,2387,breathe;ARMS:90,90,100;HEAD:0,0,-2,100;PAUSE:100;ARMS:80,80,100;HEAD:0,0,2,100;HEAD:0,0,-2,100;ARMS:90,90,100;PAUSE:100;ARMS:80,80,100;",
    "default":"IMAGE:e_DefaultContent.jpg;LED:255,255,255;HEAD:0,0,0,100;ARMS:90,90,100;",
    "distraction":"IMAGE:eyes_distraction.gif;LED-PATTERN:0,0,0,255,81,0,491,breathe;HEAD:0,-15,-20,95;ARMS:90,90,90;PAUSE:1750;HEAD:10,-15,-15,100;",
    "interest":"IMAGE:e_Admiration.jpg;LED-PATTERN:0,0,0,255,179,0,1154,breathe;HEAD:0,0,0,100;PAUSE:500;ARMS:90,90,90;",
    "joy":"IMAGE:eyes_joy.jpg; LED-PATTERN:0,0,0,255,157,0,1123,breathe; HEAD:0,0,0,90; ARMS:55,55,90;",
    "loathing": "IMAGE:eyes_loathing.jpg;LED-PATTERN:0,0,0,255,0,204,1383,breathe;HEAD:0,0,0,90;",
    "pensiveness":"IMAGE:eyes_pensiveness.jpg;LED-PATTERN:0,0,0,34,0,255,3954,breathe;HEAD:10,5,-10,100;ARMS:90,90,90;",
    "sadness":"IMAGE:eyes_sad.jpg;LED-PATTERN:0,0,0,21,0,255,3310,breathe;HEAD:0,7,0,90;ARMS:90,90,90;",
    "serenity":"HEAD:0,0,0,90;LED-PATTERN:0,0,0,0,255,145,4035,breathe;IMAGE:eyes_serenity.jpg;",
    "listen" : "IMAGE:e_DefaultContent.jpg;HEAD:0,0,0,90;LED-PATTERN:0,0,0,0,255,0,1000,breathe;ARMS:90,90,100;",
    "mad": "IMAGE:e_DefaultContent.jpg;PAUSE:1000;HEAD:-10,20,15,100;ARMS:89,89,1000;IMAGE:e_Anger.jpg;PAUSE:500;HEAD:-10,-20,-15,100;PAUSE:500;HEAD:-5,0,0,100;",
    "concerned": "IMAGE:e_ApprehensionConcerned.jpg;HEAD:-5,-25,0,500;ARMS:-89,-89,2000;",
    "grief": "IMAGE:e_Grief.jpg;ARMS:89,89,2000;HEAD:10,0,0,3000;",
    "check-surroundings-slow": "IMAGE:e_ContentLeft.jpg;HEAD:-5,0,10,500;ARMS:89,89,3000;PAUSE:2000;IMAGE:e_ContentRight.jpg;HEAD:-5,0,-10,500;PAUSE:2000;IMAGE:e_DefaultContent.jpg;HEAD:-5,0,0,500;",
    "confused": "IMAGE:e_Terror.jpg;HEAD:-5,25,0,500;PAUSE:1500;HEAD:-5,-25,0,500;PAUSE:1500;HEAD:-5,0,0,500;PAUSE:1000;ARMS:-89,-89,2000;",
    "look-left": "IMAGE:e_ContentLeft.jpg;HEAD:-5,5,10,500;ARMS:-89,89,700;",
    "yes": "IMAGE:e_Admiration.jpg;ARMS:-89,89,2000;HEAD:5,0,0,1000;PAUSE:1000;HEAD:-5,0,0,1000;",
    "walk-slow": "IMAGE:e_ContentLeft.jpg;ARMS:30,89,500;HEAD:-5,-5,15,500;PAUSE:1500;IMAGE:e_ContentRight.jpg;ARMS:89,30,500;HEAD:-5,5,-15,500;PAUSE:1500;IMAGE:e_ContentLeft.jpg;ARMS:30,89,500;HEAD:-5,-5,15,500;PAUSE:1500;IMAGE:e_ContentRight.jpg;ARMS:89,30,500;HEAD:-5,5,-15,500;",
    "hug": "IMAGE:e_Joy2.jpg;HEAD:-15,0,0,100;ARMS:-89,-89,1000;",
    "sad3": "IMAGE:e_Grief.jpg;ARMS:89,89,3000;HEAD:5,0,0,3000;",
    "worry": "IMAGE:e_ApprehensionConcerned.jpg;ARMS:29,29,1000;HEAD:10,0,0,1000;",
    "cry-slow": "IMAGE:e_EcstacyHilarious.jpg;HEAD:-5,0,30,200;PAUSE:400;HEAD:-5,25,30,200;PAUSE:400;HEAD:-5,-25,30,200;PAUSE:400;HEAD:-5,25,30,200;PAUSE:400;HEAD:-5,-25,30,200;PAUSE:400;HEAD:-5,0,-30,200;PAUSE:400;HEAD:-5,25,-30,200;PAUSE:400;HEAD:-5,-25,-30,200;PAUSE:400;HEAD:-5,25,-30,200;PAUSE:400;HEAD:-5,-25,-30,200;PAUSE:400;HEAD:-5,0,0,1000;IMAGE:e_DefaultContent.jpg;",
    "walk-angry": "IMAGE:e_Anger.jpg;HEAD:10,5,25,1000;PAUSE:1000;ARMS:39,-39,500;HEAD:10,-5,-25,1000;PAUSE:1000;ARMS:-39,39,500;HEAD:10,5,25,1000;PAUSE:1000;ARMS:39,-39,500;HEAD:10,-5,-25,1000;PAUSE:1000;ARMS:-39,39,500;HEAD:10,5,25,1000;PAUSE:1000;ARMS:39,-39,500;HEAD:10,-5,-25,1000;",
    "head-nod-slow": "IMAGE:e_DefaultContent.jpg;ARMS:-89,-89,3000;HEAD:5,0,0,500;PAUSE:700;HEAD:-5,0,0,500;PAUSE:700;HEAD:5,0,0,500;PAUSE:700;HEAD:-5,0,0,500;PAUSE:700;HEAD:5,0,0,500;PAUSE:700;HEAD:-5,0,0,500;PAUSE:700;HEAD:5,0,0,500;PAUSE:700;HEAD:-5,0,0,500;",
    "hi": "IMAGE:e_Joy.jpg;ARMS:-89,89,500;",
    "look-right": "IMAGE:e_ContentRight.jpg;HEAD:5,-5,-10,500;ARMS:89,-89,700;",
    "admire": "IMAGE:e_Admiration.jpg;HEAD:-5,0,0,200;ARMS:-89,89,2000;",
    "think": "IMAGE:e_ContentRight.jpg;HEAD:-15,-10,-10,500;PAUSE:3000;ARMS:89,89,700;HEAD:-5,0,0,700;IMAGE:e_DefaultContent.jpg;",
    "sad": "IMAGE:e_RemorseShame.jpg;ARMS:89,89,2500;HEAD:-5,0,0,2000;",
    "terror": "IMAGE:e_Terror.jpg;ARMS:-10,-10,300;HEAD:-5,0,0,300;",
    "head-up-down-nod": "IMAGE:e_DefaultContent.jpg;HEAD:-15,0,0,500;PAUSE:500;HEAD:5,0,0,500;PAUSE:500;HEAD:-15,0,0,500;PAUSE:500;HEAD:5,0,0,500;PAUSE:500;HEAD:-5,0,0,500;PAUSE:500;",
    "surprise2": "IMAGE:e_Surprise.jpg;HEAD:-10,0,0,300;ARMS:-89,-89,700;",
    "head-up-arms-up": "IMAGE:e_DefaultContent.jpg;HEAD:-25,0,0,500;ARMS:-90,-90,500;PAUSE:5000;",
    "head-down-arms-down": "IMAGE:e_DefaultContent.jpg;HEAD:25,0,0,500;ARMS:89,89,500;PAUSE:5000;"
}
CLEAR_USER_INPUT_COMMAND = "__CLEAR_USER_INPUT__"

def print_timestamp(message):
    logging.info(message)

def pcm16_max_abs(packet):
    # packet is little-endian S16LE mono
    samples = array.array('h')
    samples.frombytes(packet[:len(packet)//2*2])
    if not samples:
        return 0
    return max(abs(s) for s in samples)

class Misty():
    def __init__(self, resume_flag='n', condition = '0'):
        # Setup Misty
        self.misty_ip_address = "192.168.1.118"
        self.misty = Robot(self.misty_ip_address)
        self.condition = int(condition)
        self.stage = 0
        self.repeat = False
        self.resume_flag = resume_flag
        self.wake_word_patterns = [
            re.compile(r"\bmisty\b", re.IGNORECASE),
            re.compile(r"\bmr\.?\b", re.IGNORECASE),
            re.compile(r"\bms\.?\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*t\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*ti\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*tea\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*team\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*d\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*di\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*dean\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*dea\b", re.IGNORECASE),
            re.compile(r"\bms[dt]\b", re.IGNORECASE),
            re.compile(r"\bmissy\b", re.IGNORECASE),
            re.compile(r"\bmissing\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*c\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*g\b", re.IGNORECASE),
            re.compile(r"\b(?:ms|miss)\s*\.?\s*steve\b", re.IGNORECASE),
            re.compile(r"\bsteve\b", re.IGNORECASE),
            re.compile(r"\bmsty\b", re.IGNORECASE),
            re.compile(r"\bsteam\b", re.IGNORECASE),
            ]
        self.wake_word_detected = False
        self.last_response = None

        # create for all our custom actions
        for action_name, action_script, in custom_actions.items():
            self.misty.create_action(
                name = action_name,
                script = action_script,
                overwrite = True
            )
        self.misty.start_action(name="asleep")

        # Setup RevAI stt
        self.user_transcript_list = []
        self.cam = False
        self.user_utterance_counter = 1
        self.current_revAi_transcript = ""
        self.revAi_config = MediaConfig("audio/x-raw", "interleaved", 16000, "S16LE", 1)

        self.rtsp_url = None
        self.process = None
        self.op1 = None
        self.audio_thread = None
        self.stream_running = False
        self.revai_active = False
        self.audio_queue = None
        self.packet_size = 4096
        self.stream_lock = threading.Lock()

        self.last_voice_time = time.time()
        self.speech_started = False
        self.vad_lock = threading.Lock()
        self.vad_threshold = 2000
        self.silence_timeout = 2.0 # really important factor
        self.finalize_wait = 1.0

        # Setup Gemini llm
        genai.configure(api_key=os.getenv('GEMINI_KEY'))
        with open("main_prompt.txt", encoding="utf-8", errors="replace") as f:
            system_instruction = f.read()
        f.close()
        self.model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            system_instruction = system_instruction,
            generation_config={"temperature": 0, "response_mime_type": "application/json"}
        )
        self.chat = self.model.start_chat()

        # Setup OpenAI tts
        self.openai_client = openai.OpenAI(api_key = os.getenv('OPENAI_KEY'))
        self.audio_file = "output.mp3"
        self.tts_instruction = "Speak in a neutral tone."

        if self.resume_flag.lower() == 'y':
            with open("resume.mp3", "rb") as f:
                encoded = base64.b64encode(f.read()).decode("utf-8")

            self.misty.save_audio("resume_speech.mp3", encoded, False, True)
            self.misty.play_audio("resume_speech.mp3", 70)
            time.sleep(8)

        self.execute_human_robot_dialogue()

    def is_wake_word_detected(self, text):
        return any(pattern.search(text) for pattern in self.wake_word_patterns)
    
    def extract_words(self, text):
        wake_start = None
        for pattern in self.wake_word_patterns:
            m = pattern.search(text)
            if m and (wake_start is None or m.start() < wake_start):
                wake_start = m.start()

        if wake_start is None:
            return ""

        punct_chars = {'.', ',', '?', '!'}
        last_punct_idx = -1

        for i in range(wake_start - 1, -1, -1):
            if text[i] in punct_chars:
                last_punct_idx = i
                break

        start = last_punct_idx + 1
        while start < len(text) and text[start].isspace():
            start += 1

        return text[start:].strip()

    def start_listening(self):
        # startup the robot's camera streaming and RevAi speech-to-text
        self.misty.start_action(name="listen")

        if not self.stream_running:
            self.start_cam_persistent()
            self.start_audio_pipeline_persistent()

        self.audio_queue = queue.Queue(maxsize=100)

        self.init_revai_from_queue()
    
    def start_cam_persistent(self):
        self.rtsp_url = f'rtsp://{self.misty_ip_address}:1936'

        stat = self.misty.get_av_streaming_service_enabled()
        sleep(0.1)
        if not stat.json()["result"]:
            self.misty.enable_av_streaming_service()
        sleep(0.1)
        self.misty.stop_av_streaming()
        sleep(0.5) #play with this variable to change listening light time
        self.misty.start_av_streaming(url="rtspd:1936", width=1920, height=1080, frameRate=30)
        sleep(0.5)

        self.cam = True
    
    def start_audio_pipeline_persistent(self):
        """Start FFmpeg once; continuously read raw PCM audio forever."""
        with self.stream_lock:
            if self.stream_running:
                return

            if not self.cam:
                self.start_cam_persistent()

            # Low-latency RTSP/FFmpeg input tuning (copied from your group's approach)
            self.process = (
                ffmpeg
                .input(self.rtsp_url, **{
                    "use_wallclock_as_timestamps": "1",
                    "rtsp_transport": "tcp",
                    "fflags": "nobuffer+discardcorrupt",
                    "flags": "low_delay",
                    "probesize": "32",
                    "analyzeduration": "0",
                })
            )

            # Output raw PCM to stdout (same format RevAI expects)
            self.op1 = (
                self.process.output(
                    '-',
                    format='s16le',
                    acodec='pcm_s16le',
                    ac=1,
                    ar='16000',
                    loglevel='quiet'
                ).run_async(pipe_stdout=True)
            )

            self.stream_running = True

            # Start background drain thread
            self.audio_thread = threading.Thread(target=self._audio_drain_loop, daemon=True)
            self.audio_thread.start()
    
    def _audio_drain_loop(self):
        """Continuously read audio; forward to queue only while revai_active."""
        while self.stream_running:
            try:
                packet = self.op1.stdout.read(self.packet_size)
                if not packet:
                    #logging.warning("RTSP/FFmpeg audio stream ended.")
                    self._restart_audio_pipeline()
                    return

                amp = pcm16_max_abs(packet)
                with self.vad_lock:
                    if amp > self.vad_threshold:
                        self.last_voice_time = time.time()
                        self.speech_started = True

                # Forward to RevAI only when listening
                if self.revai_active and self.audio_queue is not None:
                    try:
                        self.audio_queue.put_nowait(packet)
                    except queue.Full:
                        # Drop oldest to keep latency low
                        try:
                            _ = self.audio_queue.get_nowait()
                            self.audio_queue.put_nowait(packet)
                        except Exception:
                            pass

            except Exception as e:
                logging.error(f"Audio drain loop error: {e}")
                self._restart_audio_pipeline()
                return

    def _restart_audio_pipeline(self):
        with self.stream_lock:
            self.stream_running = False
            self.revai_active = False
            self.audio_queue = None

            if self.op1:
                try:
                    self.op1.terminate()
                except Exception:
                    pass
                self.op1 = None

            # Try to restart after a short pause
            time.sleep(1.0)
            try:
                self.start_audio_pipeline_persistent()
            except Exception as e:
                logging.error(f"Failed to restart audio pipeline: {e}")

    def init_revai_from_queue(self):
        self.generator_stop_event = threading.Event()
        with self.vad_lock:
            self.last_voice_time = time.time()
            self.speech_started = False
        self.revai_active = True

        revai_client = RevAiStreamingClient(os.getenv("REVAI_API_KEY"), self.revAi_config)

        silence_timeout = self.silence_timeout
        finalize_wait = self.finalize_wait
        last_final_text = ""
        partial_text = ""
        silence_began_at = None
        last_partial_text = ""

        def audio_generator():
            while self.revai_active and not self.generator_stop_event.is_set():
                try:
                    packet = self.audio_queue.get(timeout=0.1)
                    yield packet
                except queue.Empty:
                    continue
        
        def silence_watcher():
            nonlocal silence_began_at
            while self.revai_active and not self.generator_stop_event.is_set():
                with self.vad_lock:
                    speech_started = self.speech_started
                    since_voice = time.time() - self.last_voice_time

                if speech_started and since_voice >= silence_timeout:
                    if silence_began_at is None:
                        silence_began_at = time.time()

                    if time.time() - silence_began_at >= finalize_wait:
                        self.current_revAi_transcript = last_final_text or last_partial_text
                        self._safe_revai_end(revai_client)
                        return
                else:
                    silence_began_at = None

                time.sleep(0.05)

        watcher_thread = threading.Thread(target=silence_watcher, daemon=True)
        watcher_thread.start()

        try:
            stream = revai_client.start(audio_generator())

            for msg in stream:
                if not self.revai_active:
                    break

                response = json.loads(msg)
                rtype = response.get("type")

                if rtype == "hypothesis":
                    partial_text = " ".join(e["value"] for e in response.get("elements", []))
                    partial_text = partial_text.strip()
                    if partial_text:
                        last_partial_text = partial_text

                        if self.is_wake_word_detected(partial_text):
                            self.wake_word_detected = True
                            print("Partial: Wake Word Detects")

                elif rtype == "final":
                    text = " ".join(e["value"] for e in response.get("elements", []))
                    text = text.strip()
                    if text:
                        print(f"Misty Heard: {text}")
                        last_final_text = (last_final_text + " " + text).strip()

                    if self.is_wake_word_detected(text):
                        self.wake_word_detected = True
                        last_final_text = self.extract_words(text)
                        print("Final: Wake Word Detects")

            if self.revai_active:
                self.current_revAi_transcript = last_final_text or last_partial_text
                self._safe_revai_end(revai_client)

        except KeyboardInterrupt:
            self.stop_revai_session()
            try:
                revai_client.end()
            except Exception:
                pass
        
        except Exception:
            self.stop_revai_session()
            try:
                revai_client.end()
            except Exception:
                pass

        finally:
            self.user_utterance_counter += 1
    
    def stop_revai_session(self):
        self.generator_stop_event.set()
        self.revai_active = False
        self.audio_queue = None
    
    def _safe_revai_end(self, revai_client):
        """End RevAI session without crashing on websocket race conditions."""
        try:
            # stop generator first
            self.stop_revai_session()
            time.sleep(0.05)  # let _send_data thread observe stop
            revai_client.end()
        except (BrokenPipeError, ConnectionResetError, OSError) as e:
            # These happen if the websocket is already closed; safe to ignore.
            logging.debug(f"RevAI end() race ignored: {type(e).__name__}: {e}")
        except Exception as e:
            logging.warning(f"Unexpected error ending RevAI session: {type(e).__name__}: {e}")

    def execute_human_robot_dialogue(self):
        if self.condition == 1 and (not self.resume_flag.lower() == 'y'):
            while True:
                with open("start_flag.txt", encoding="utf-8", errors="replace") as f:
                    start_flag = f.read().strip()

                if start_flag == "1":
                    print_timestamp("Experiment Starts")
                    self.repeat = False
                    self.wake_word_detected = False
                    self.current_revAi_transcript = ""
                    break

                self.wake_word_detected = False
                self.current_revAi_transcript = ""
                self.start_listening()

                if self.wake_word_detected:
                    user_input = self.current_revAi_transcript
                    with open("user_input.txt", "w") as f:
                        f.write(user_input)
                    break

            while True:
                self.wake_word_detected = False
                self.current_revAi_transcript = ""
                time.sleep(0.2)

                with open("start_flag.txt", encoding="utf-8", errors="replace") as f:
                    start_flag = f.read().strip()

                if start_flag == "1":
                    print_timestamp("Experiment Starts")
                    self.repeat = False
                    self.wake_word_detected = False
                    self.current_revAi_transcript = ""
                    break

                with open("teleoperation_response.txt", encoding="utf-8", errors="replace") as f:
                    response_text = f.read().strip()

                if not response_text:
                    continue
                if response_text == self.last_response:
                    continue

                if response_text == CLEAR_USER_INPUT_COMMAND:
                    self.last_response = response_text
                    self.current_revAi_transcript = ""
                    self.wake_word_detected = False

                    with open("user_input.txt", "w") as f:
                        f.truncate(0)

                    while True:
                        with open("start_flag.txt", encoding="utf-8", errors="replace") as f:
                            start_flag = f.read().strip()

                        if start_flag == "1":
                            print_timestamp("Experiment Starts")
                            self.repeat = False
                            self.wake_word_detected = False
                            self.current_revAi_transcript = ""
                            break

                        self.wake_word_detected = False
                        self.current_revAi_transcript = ""
                        self.start_listening()

                        if self.wake_word_detected:
                            user_input = self.current_revAi_transcript
                            with open("user_input.txt", "w") as f:
                                f.write(user_input)
                            break

                    if start_flag == "1":
                        break

                    continue

                if response_text == "Thanks. I have received and reviewed these resumes.":
                    self.misty.start_action(name="head-nod-slow")
                else:
                    self.misty.start_action(name="joy")

                self.last_response = response_text

                with self.openai_client.audio.speech.with_streaming_response.create(
                        model="gpt-4o-mini-tts",
                        voice="coral",
                        input=response_text,
                        instructions=self.tts_instruction,
                ) as response:
                    with open(self.audio_file, "wb") as f:
                        for chunk in response.iter_bytes():
                            f.write(chunk)

                with open(self.audio_file, "rb") as f:
                    encoded = base64.b64encode(f.read()).decode("utf-8")

                self.misty.save_audio("manipulated_speech.mp3", encoded, False, True)
                self.misty.play_audio("manipulated_speech.mp3", 70)

                audio = MP3("output.mp3")
                sleep(audio.info.length + 0.5)

                with open("start_flag.txt", encoding="utf-8", errors="replace") as f:
                    start_flag = f.read().strip()

                if start_flag == "1":
                    print_timestamp("Experiment Starts")
                    self.repeat = False
                    self.wake_word_detected = False
                    self.current_revAi_transcript = ""
                    break

                while True:
                    with open("start_flag.txt", encoding="utf-8", errors="replace") as f:
                        start_flag = f.read().strip()

                    if start_flag == "1":
                        print_timestamp("Experiment Starts")
                        self.repeat = False
                        self.wake_word_detected = False
                        self.current_revAi_transcript = ""
                        break

                    self.wake_word_detected = False
                    self.current_revAi_transcript = ""
                    self.start_listening()

                    if self.wake_word_detected:
                        user_input = self.current_revAi_transcript
                        with open("user_input.txt", "w") as f:
                            f.write(user_input)
                        break

                if start_flag == "1":
                    break
        
        while True:
            if not self.wake_word_detected:
                if not self.repeat:
                    print("No word detects")
                    self.start_listening()
                    time.sleep(0.05)
                    continue

            if self.repeat:
                self.repeat = False

            if self.wake_word_detected:
                self.wake_word_detected = False

            time.sleep(0.05)
            user_input = self.current_revAi_transcript
            if not user_input:
                self.start_listening()
                time.sleep(0.05)
                continue
            print_timestamp(f"Misty Heard: {user_input}")

            if self.condition == 2:
                with open("user_input.txt", 'w') as f:
                    f.write(user_input)

            # Responses from Gemini
            raw_response = self.chat.send_message(user_input)
            response_json_dict = json.loads(raw_response.text) 
            response_text = response_json_dict["msg"]
            response_expression = response_json_dict["expression"]
            response_resume = response_json_dict.get("repeat", False)
            if isinstance(response_resume, bool):
                self.repeat = response_resume
            elif isinstance(response_resume, str):
                self.repeat = response_resume.strip().lower() == "true"
            else:
                self.repeat = False

            print_timestamp(f"Misty Said: {response_text}")
            print_timestamp(f"Misty Behaved: {response_expression}")

            #OpenAI text-to-speech: generative speech and saving to a file
            with self.openai_client.audio.speech.with_streaming_response.create(
                    model="gpt-4o-mini-tts",
                    voice="coral",
                    input=response_text,
                    instructions=self.tts_instruction,
            ) as response:
                #response.stream_to_file(self.speech_file_path_local)
                with open(self.audio_file, "wb") as f:
                    for chunk in response.iter_bytes():
                        f.write(chunk)

            with open(self.audio_file, "rb") as f:
                encoded = base64.b64encode(f.read()).decode("utf-8")

            if self.condition == 2:
                with open("LLM_response.txt", 'w') as f:
                    f.write(response_text)

            # start action
            if (response_expression in custom_actions):
                self.misty.start_action(name=response_expression)
            else:
                self.misty.start_action(name="default")

            # play speech
            self.misty.save_audio("manipulated_speech.mp3", encoded, False, True)
            self.misty.play_audio("manipulated_speech.mp3", 70)

            audio = MP3("output.mp3")
            sleep(audio.info.length + 0.5)

            self.start_listening()

if __name__ == "__main__":
    partipant_code = input("Enter participant code: \n")
    log_filename = f"{partipant_code}.txt"
    logging.basicConfig(
        level=logging.INFO,
        format='[%(asctime)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        handlers=[
            logging.FileHandler(log_filename),
            logging.StreamHandler()
        ]
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    print_timestamp(f"Participant code: {partipant_code}")

    condition = input("Enter '0' for Autonomous, '1' for Tele-operated, '2' for LLM-controlled: \n")
    print_timestamp(f"Condition: {condition}")

    resume_flag = input("Enter 'y' to resume the interaction. Enter any other key to skip: \n")

    Misty(resume_flag, condition)