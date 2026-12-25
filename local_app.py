import json
import pickle

import cv2
import mediapipe as mp
import streamlit as st
import streamlit.components.v1 as components

# Load model
with open("sign_model.pkl", "rb") as f:
    model = pickle.load(f)

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

st.title("AI-Based Sign Language to Speech & Text Translator")
st.write("Turn on the camera and show a hand sign.")

camera_on = st.toggle("Camera ON")

frame_box = st.empty()
text_box = st.empty()
voice_box = st.empty()

if camera_on:
    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW) # laptop webcam (Windows)
    spoken_sign = ""

    try:
        with mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        ) as hands:
            while True:
                ok, img = camera.read()
                if not ok:
                    st.error("Camera open avvaledu. Vere apps/tabs lo camera close cheyyandi.")
                    break

                rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb)

                if result.multi_hand_landmarks:
                    hand_lms = result.multi_hand_landmarks[0]
                    mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)

                    landmark_list = []
                    for lm in hand_lms.landmark:
                        landmark_list.extend([lm.x, lm.y, lm.z])

                    sign = str(model.predict([landmark_list])[0])
                    cv2.putText(img, sign, (10, 50), cv2.FONT_HERSHEY_SIMPLEX,
                                1.2, (0, 255, 0), 3)

                    # Show and speak only when the sign changes
                    if sign != spoken_sign:
                        spoken_sign = sign
                        text_box.success(f"Detected Sign: {sign}")
                        with voice_box:
                            components.html(
                                f"""
                                <script>
                                const speech = new SpeechSynthesisUtterance({json.dumps(sign)});
                                speech.lang = "en-US";
                                window.speechSynthesis.cancel();
                                window.speechSynthesis.speak(speech);
                                </script>
                                """,
                                height=0,
                            )

                frame_box.image(img, channels="BGR")
    finally:
        camera.release()

