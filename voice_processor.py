"""
Voice Processing Module for EOC AI Agent
Handles speech recognition and text-to-speech functionality
"""

import speech_recognition as sr
import pyttsx3
import threading
import queue
import time
from typing import Optional, Callable
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceProcessor:
    def __init__(self, language: str = "en-US"):
        """
        Initialize voice processor
        
        Args:
            language: Language code for speech recognition (default: en-US)
        """
        self.language = language
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.tts_engine = pyttsx3.init()
        
        # Configure TTS
        self._configure_tts()
        
        # Voice input state
        self.is_listening = False
        self.audio_queue = queue.Queue()
        self.stop_listening = None
        
        # Callbacks
        self.on_voice_input: Optional[Callable[[str], None]] = None
        self.on_listening_start: Optional[Callable[[], None]] = None
        self.on_listening_stop: Optional[Callable[[], None]] = None
        
        # Calibrate microphone
        self._calibrate_microphone()
    
    def _configure_tts(self):
        """Configure text-to-speech engine"""
        try:
            # Set voice properties
            voices = self.tts_engine.getProperty('voices')
            if voices:
                # Try to find a clear, professional voice
                for voice in voices:
                    if 'english' in voice.name.lower() or 'us' in voice.id.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
            
            # Set speech rate (words per minute)
            self.tts_engine.setProperty('rate', 180)
            
            # Set volume (0.0 to 1.0)
            self.tts_engine.setProperty('volume', 0.9)
            
            logger.info("TTS engine configured successfully")
            
        except Exception as e:
            logger.error(f"Error configuring TTS: {e}")
    
    def _calibrate_microphone(self):
        """Calibrate microphone for ambient noise"""
        try:
            logger.info("Calibrating microphone for ambient noise...")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
            logger.info("Microphone calibration complete")
        except Exception as e:
            logger.error(f"Error calibrating microphone: {e}")
    
    def start_listening(self, timeout: int = 5, phrase_time_limit: int = 10):
        """
        Start listening for voice input
        
        Args:
            timeout: Timeout in seconds for listening
            phrase_time_limit: Maximum time for a single phrase
        """
        if self.is_listening:
            logger.warning("Already listening")
            return
        
        try:
            self.is_listening = True
            
            if self.on_listening_start:
                self.on_listening_start()
            
            # Start listening in background
            self.stop_listening = self.recognizer.listen_in_background(
                self.microphone,
                self._process_audio,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit
            )
            
            logger.info("Started listening for voice input")
            
        except Exception as e:
            logger.error(f"Error starting voice input: {e}")
            self.is_listening = False
    
    def stop_voice_listening(self):
        """Stop listening for voice input"""
        if not self.is_listening:
            return
        
        try:
            if self.stop_listening:
                self.stop_listening(wait_for_stop=False)
            
            self.is_listening = False
            
            if self.on_listening_stop:
                self.on_listening_stop()
            
            logger.info("Stopped listening for voice input")
            
        except Exception as e:
            logger.error(f"Error stopping voice input: {e}")
    
    def _process_audio(self, recognizer, audio):
        """
        Process audio input and convert to text
        
        Args:
            recognizer: Speech recognizer instance
            audio: Audio data
        """
        try:
            # Recognize speech using Google Speech Recognition
            text = recognizer.recognize_google(audio, language=self.language)
            
            if text and self.on_voice_input:
                logger.info(f"Recognized speech: {text}")
                self.on_voice_input(text)
            
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
        except sr.RequestError as e:
            logger.error(f"Speech recognition service error: {e}")
        except Exception as e:
            logger.error(f"Error processing audio: {e}")
    
    def speak(self, text: str, interrupt: bool = True):
        """
        Convert text to speech
        
        Args:
            text: Text to speak
            interrupt: Whether to interrupt current speech
        """
        try:
            if interrupt:
                self.tts_engine.stop()
            
            # Add emergency-specific emphasis for certain keywords
            emphasized_text = self._emphasize_emergency_keywords(text)
            
            self.tts_engine.say(emphasized_text)
            self.tts_engine.runAndWait()
            
            logger.info(f"Spoke text: {text[:50]}...")
            
        except Exception as e:
            logger.error(f"Error in text-to-speech: {e}")
    
    def _emphasize_emergency_keywords(self, text: str) -> str:
        """
        Add emphasis to emergency-related keywords
        
        Args:
            text: Original text
            
        Returns:
            Text with emphasized keywords
        """
        emergency_keywords = {
            'evacuation': 'EVACUATION',
            'emergency': 'EMERGENCY',
            'critical': 'CRITICAL',
            'urgent': 'URGENT',
            'danger': 'DANGER',
            'fire': 'FIRE',
            'flood': 'FLOOD',
            'earthquake': 'EARTHQUAKE',
            'wildfire': 'WILDFIRE',
            'immediate': 'IMMEDIATE',
            'evacuate': 'EVACUATE',
            'shelter': 'SHELTER',
            'warning': 'WARNING',
            'alert': 'ALERT'
        }
        
        emphasized_text = text
        for keyword, emphasis in emergency_keywords.items():
            emphasized_text = emphasized_text.replace(keyword, emphasis)
        
        return emphasized_text
    
    def speak_emergency_alert(self, alert_text: str):
        """
        Speak emergency alert with special formatting
        
        Args:
            alert_text: Alert text to speak
        """
        try:
            # Stop any current speech
            self.tts_engine.stop()
            
            # Format alert text
            formatted_alert = f"EMERGENCY ALERT. {alert_text}. Repeat. EMERGENCY ALERT. {alert_text}."
            
            # Speak with emphasis
            self.speak(formatted_alert, interrupt=True)
            
            logger.info("Spoke emergency alert")
            
        except Exception as e:
            logger.error(f"Error speaking emergency alert: {e}")
    
    def get_available_voices(self) -> list:
        """
        Get list of available TTS voices
        
        Returns:
            List of available voices
        """
        try:
            voices = self.tts_engine.getProperty('voices')
            return [{'id': voice.id, 'name': voice.name} for voice in voices]
        except Exception as e:
            logger.error(f"Error getting voices: {e}")
            return []
    
    def set_voice(self, voice_id: str):
        """
        Set TTS voice
        
        Args:
            voice_id: Voice ID to use
        """
        try:
            self.tts_engine.setProperty('voice', voice_id)
            logger.info(f"Set voice to: {voice_id}")
        except Exception as e:
            logger.error(f"Error setting voice: {e}")
    
    def set_speech_rate(self, rate: int):
        """
        Set speech rate
        
        Args:
            rate: Speech rate in words per minute
        """
        try:
            self.tts_engine.setProperty('rate', rate)
            logger.info(f"Set speech rate to: {rate}")
        except Exception as e:
            logger.error(f"Error setting speech rate: {e}")
    
    def set_volume(self, volume: float):
        """
        Set TTS volume
        
        Args:
            volume: Volume level (0.0 to 1.0)
        """
        try:
            self.tts_engine.setProperty('volume', volume)
            logger.info(f"Set volume to: {volume}")
        except Exception as e:
            logger.error(f"Error setting volume: {e}")
    
    def test_voice_system(self):
        """Test the voice system"""
        try:
            logger.info("Testing voice system...")
            
            # Test TTS
            self.speak("Voice system test. Speech recognition and text-to-speech are working correctly.")
            
            # Test listening
            logger.info("Testing speech recognition...")
            self.start_listening(timeout=3, phrase_time_limit=5)
            time.sleep(3)
            self.stop_voice_listening()
            
            logger.info("Voice system test complete")
            
        except Exception as e:
            logger.error(f"Error testing voice system: {e}")

# Example usage and testing
if __name__ == "__main__":
    def on_voice_input(text: str):
        print(f"Voice input received: {text}")
    
    def on_listening_start():
        print("Started listening...")
    
    def on_listening_stop():
        print("Stopped listening...")
    
    # Initialize voice processor
    voice_processor = VoiceProcessor()
    
    # Set callbacks
    voice_processor.on_voice_input = on_voice_input
    voice_processor.on_listening_start = on_listening_start
    voice_processor.on_listening_stop = on_listening_stop
    
    # Test the system
    voice_processor.test_voice_system()
    
    # Example: Start listening and speak response
    print("Starting voice interaction...")
    voice_processor.start_listening()
    
    # Simulate some interaction
    time.sleep(2)
    voice_processor.speak("Hello, I'm your EOC AI Assistant. How can I help you today?")
    
    # Keep running for a bit
    time.sleep(10)
    
    # Stop listening
    voice_processor.stop_voice_listening()
    print("Voice interaction complete")


