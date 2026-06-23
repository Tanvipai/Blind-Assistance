import win32com.client
import pythoncom
import threading
import queue

class AudioAlert:
    def __init__(self):
        print("Initializing AudioAlert with Windows SAPI...")
        self.speech_queue = queue.Queue(maxsize=1)  # drop old alerts if a new one comes in. no point saying something outdated
        self.active = True

        self.thread = threading.Thread(target=self._speech_loop, daemon=True)
        self.thread.start()

        print("Audio system ready")

    def _speech_loop(self):
        pythoncom.CoInitialize()
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        speaker.Rate = 4  #default rate is painfully slow for real-time alerts
        speaker.Volume = 100

        while self.active:
            try:
                text = self.speech_queue.get(timeout=1)
                if text is None:
                    break

                print(f"[SPEAKING] {text}")
                speaker.Speak(text)
                print(f"[DONE] {text}")

            except queue.Empty:
                continue
            except Exception as e:
                print(f"ERROR in speech worker: {e}")

        pythoncom.CoUninitialize()

    def speak(self, text):
        if self.speech_queue.full():
            try:
                self.speech_queue.get_nowait()
                print(f"[DROPPED old message]")
            except queue.Empty:
                pass

        self.speech_queue.put(text)
        print(f"[QUEUED] {text}")

    def stop(self):
        self.active = False
        self.speech_queue.put(None)
