import speech_recognition as sr

def listen_to_user(device_index=None):
    """
    Captures speech input from the user, converts it to text, and handles common errors.
    
    Args:
        device_index (int, optional): The index of the microphone to use. 
                                      If None, the system default is used.
    """
    recognizer = sr.Recognizer()
    
    # Set the pause detection threshold: seconds of non-speaking audio before a 
    # phrase is considered complete.
    recognizer.pause_threshold = 1.2
    
    with sr.Microphone(device_index=device_index) as source:
        
        print("Calibrating for ambient noise...")
        try:
            # Calibrate to filter out background noise.
            recognizer.adjust_for_ambient_noise(source, duration=1)
            print("Calibration complete. Listening for a pause...")
        except Exception as e:
            print(f"Could not calibrate microphone: {e}")
            
        try:
            # Listen for the user's input. The recognizer stops automatically after a pause.
            # The timeout remains to stop if no speech starts at all.
            audio = recognizer.listen(source, timeout=8) 
            
            print("Recognizing...")
            text = recognizer.recognize_google(audio)
            print(f"User said: {text}")
            return text

        except sr.WaitTimeoutError:
            print("No speech detected within the time limit.")
            return None
        except sr.UnknownValueError:
            print("Google Speech Recognition could not understand the audio.")
            return None
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            return None
        except Exception as e:
            print(f"An unexpected error occurred during speech recognition: {e}")
            return None

if __name__ == '__main__':
    # This block is for testing purposes. It helps you find your microphone's device index.
    # Run this file directly (`python speech_to_text.py`) to see a list of available microphones.
    print("\nAvailable microphones:")
    for index, name in enumerate(sr.Microphone.list_microphone_names()):
        print(f"  Microphone with index {index}: \"{name}\"")
    
    print("\n--- Starting a test listen in 3 seconds ---")
    import time
    time.sleep(3)
    
    # Replace 'None' with the correct index for your microphone if needed.
    recognized_text = listen_to_user(device_index=None) 
    
    if recognized_text:
        print(f"\nTest successful. Recognized text: '{recognized_text}'")
    else:
        print("\nTest finished. No text was recognized.")