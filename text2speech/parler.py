import torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer
import sounddevice as sd
import time
from pythonosc import udp_client
from pythonosc.dispatcher import Dispatcher
from pythonosc.osc_server import ThreadingOSCUDPServer
import threading
import gc
import queue
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Network configuration
PARLER_IP = "127.0.0.1"
PARLER_PORT = 9000
PARLER_RESPONSE_PORT = 9001

def load_model():
    try:
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        logger.info(f"Loading model on device: {device}")
        
        # Clear GPU cache before loading
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        model = ParlerTTSForConditionalGeneration.from_pretrained("parler-tts/parler-tts-mini-v1").to(device)
        tokenizer = AutoTokenizer.from_pretrained("parler-tts/parler-tts-mini-v1")
        
        logger.info("Model loaded successfully")
        return model, tokenizer, device
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        raise

class ParlerHandler:
    def __init__(self):
        self.model, self.tokenizer, self.device = load_model()
        self.description = "Cate Blanchett, speaking in a slow and emotional way"
        self.input_ids = self.tokenizer(self.description, return_tensors="pt").input_ids.to(self.device)
        self.response_client = udp_client.SimpleUDPClient("127.0.0.1", PARLER_RESPONSE_PORT)
        
        # Audio management
        self.audio_queue = queue.Queue()
        self.audio_thread = None
        self.is_playing = False
        self.audio_lock = threading.Lock()
        
        # Start audio processing thread
        self.start_audio_thread()

    def start_audio_thread(self):
        """Start dedicated thread for audio playback"""
        self.audio_thread = threading.Thread(target=self._audio_worker, daemon=True)
        self.audio_thread.start()
        logger.info("Audio worker thread started")

    def _audio_worker(self):
        """Worker thread that processes audio queue"""
        while True:
            try:
                audio_data = self.audio_queue.get(timeout=1.0)
                if audio_data is None:  # Shutdown signal
                    break
                
                audio_arr, sampling_rate = audio_data
                self._play_audio_safe(audio_arr, sampling_rate)
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Audio worker error: {e}")
                # Reset audio device on error
                try:
                    sd.stop()
                except:
                    pass

    def _play_audio_safe(self, audio_arr, sampling_rate):
        """Safe audio playback with error handling"""
        with self.audio_lock:
            try:
                self.is_playing = True
                logger.info("Starting audio playback")
                
                sd.play(audio_arr, sampling_rate)
                sd.wait()
                
                logger.info("Audio played successfully")
            except Exception as e:
                logger.error(f"Audio playback error: {e}")
                # Try to reset sound device
                try:
                    sd.stop()
                except:
                    pass
            finally:
                self.is_playing = False
                # Force garbage collection after each audio playback
                gc.collect()
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

    def generate_audio(self, text):
        """Generate audio with comprehensive error handling"""
        try:
            logger.info(f"Generating audio for: {text[:50]}...")
            start_time = time.time()
            
            # Clear GPU cache before generation
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            prompt_input_ids = self.tokenizer(text+"    ", return_tensors="pt").input_ids.to(self.device)
            generation = self.model.generate(input_ids=self.input_ids, prompt_input_ids=prompt_input_ids)
            audio_arr = generation.cpu().numpy().squeeze()
            
            generation_time = time.time() - start_time
            logger.info(f"Audio generated in {generation_time:.2f} seconds")
            
            return audio_arr, self.model.config.sampling_rate
            
        except torch.cuda.OutOfMemoryError:
            logger.error("GPU out of memory during audio generation")
            # Clear GPU cache and retry once
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            raise
        except Exception as e:
            logger.error(f"Audio generation error: {e}")
            raise

    def prompt_handler(self, address, *args):
        """Handle incoming OSC messages for text-to-speech"""
        logger.info(f"Received message on {address}: {args}")
        
        if not args or not isinstance(args[0], str):
            logger.warning("Invalid message format")
            return
            
        text = args[0]
        if not text.strip():
            logger.warning("Empty text received")
            return
        
        try:
            # Generate audio
            audio_arr, sampling_rate = self.generate_audio(text)
            
            # Send completion message BEFORE queuing audio
            self.response_client.send_message("/audio_complete", text)
            
            # Queue audio for playback (non-blocking)
            self.audio_queue.put((audio_arr, sampling_rate))
            logger.info("Audio queued for playback")
            
        except Exception as e:
            logger.error(f"Error in prompt_handler: {e}")
            # Send error response
            try:
                self.response_client.send_message("/audio_error", str(e))
            except:
                pass
            # Try to reset sound device on error
            try:
                sd.stop()
            except:
                pass
    
    def shutdown_handler(self, address, *args):
        """Handle shutdown signal"""
        logger.info("Received shutdown signal, exiting...")
        try:
            # Stop any playing audio
            sd.stop()
            # Send shutdown signal to audio worker
            self.audio_queue.put(None)
            if self.audio_thread:
                self.audio_thread.join(timeout=2.0)
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
        
        import sys
        sys.exit(0)

    def start_osc_server(self):
        """Start OSC server to listen for incoming messages"""
        try:
            dispatcher = Dispatcher()
            dispatcher.map("/prompt", self.prompt_handler)
            dispatcher.map("/shutdown", self.shutdown_handler)
            
            # Use ThreadingOSCUDPServer instead of BlockingOSCUDPServer
            server = ThreadingOSCUDPServer(
                (PARLER_IP, PARLER_PORT), 
                dispatcher
            )
            logger.info(f"Parler TTS listening on {PARLER_IP}:{PARLER_PORT}")
            server.serve_forever()
        except Exception as e:
            logger.error(f"Server error: {e}")
            raise

def main():
    try:
        parler = ParlerHandler()
        parler.start_osc_server()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise

if __name__ == "__main__":
    main()