import azure.cognitiveservices.speech as speechsdk
import os

# Replace with your own key and region from the Azure portal.
speech_key, service_region = "Insert API KEY", "eastasia"

# Create a SpeechConfig object using your subscription key and region.
speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=service_region)

# Set the voice for the text-to-speech. "en-US-AndrewMultilingualNeural" is the neural voice.
speech_config.speech_synthesis_voice_name = "en-US-AndrewNeural"

# Create a SpeechSynthesizer object to output the audio to the default speaker.
speech_synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config)

def speak_tts(text):
    """
    Converts text to speech using the Azure Speech SDK.

    Args:
        text (str): The text string to be synthesized into speech.
    """
    if not text:
        print("speak_tts: No text provided to synthesize.")
        return

    # Call the asynchronous synthesis method and wait for it to complete.
    result = speech_synthesizer.speak_text_async(text).get()

    # Check the result of the synthesis operation.
    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        print(f"Speech synthesized successfully for: '{text}'")
    elif result.reason == speechsdk.ResultReason.Canceled:
        cancellation_details = result.cancellation_details
        print(f"Speech synthesis canceled: {cancellation_details.reason}")
        if cancellation_details.reason == speechsdk.CancellationReason.Error:
            print(f"Error details: {cancellation_details.error_details}")

# This part can be used to test the function directly if this script is run alone.
if __name__ == "__main__":
    test_text = "Hello, this is a test of the Azure Text-to-Speech function."
    speak_tts(test_text)
