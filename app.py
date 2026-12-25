import json
import pickle

import cv2
import mediapipe as mp
import numpy as np
import streamlit as st
import streamlit.components.v1 as components

# Load model
with open("sign_model.pkl", "rb") as f:
    model = pickle.load(f)

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

st.title("AI-Based Sign Language to Speech & Text Translator")
st.write("Show a hand sign and click Take Photo.")

photo = st.camera_input("Camera")

if photo is not None:
    # Turn the photo bytes into an OpenCV image
    data = np.frombuffer(photo.getvalue(), np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)

    with mp_hands.Hands(
        static_image_mode=True,
        max_num_hands=1,
        min_detection_confidence=0.5,
    ) as hands:
        result = hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

    if result.multi_hand_landmarks:
        hand_lms = result.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)

        landmark_list = []
        for lm in hand_lms.landmark:
            landmark_list.extend([lm.x, lm.y, lm.z])

        sign = str(model.predict([landmark_list])[0])

        st.image(img, channels="BGR")
        st.success(f"Detected Sign: {sign}")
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
    else:
        st.warning("Hand kanipinchaledu. Cheyyi motham frame lo petti malli try cheyyandi.")

