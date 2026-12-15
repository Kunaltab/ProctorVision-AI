from flask import Flask, render_template, Response, request, jsonify, session, redirect, url_for
from backend.db_helper import insert_signup, search_login_credentials
import os
import secrets
import ast

from pathlib import Path

model_path = Path(__file__).resolve().parent / "shape_predictor_model" / "shape_predictor_68_face_landmarks.dat"
if not model_path.is_file():
    raise SystemExit("Missing facial landmark model. Run: python scripts/download_landmarks.py")
import main

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

"""
Code for the database backend server. 
"""
#Receiving the sign_up data credientals 
@app.route('/signup_data', methods=['POST'])
def signup_data():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}
    if not all(isinstance(data.get(key), str) and data[key].strip() for key in ('signupEmail', 'username', 'signupPassword')):
        return jsonify(success=False, message='All fields are required.'), 400
    # print(data)
    # print(insert_signup(data['signupEmail'], data['username'], data['signupPassword']))
    if((insert_signup(data['signupEmail'], data['username'], data['signupPassword'])) == 1):
        response_data = {'success': True, 'message': 'Account created successfully. Please log in.'}
    else:
        response_data = {'success': False, 'message': 'Account could not be created. Email or username may already exist.'}
    return jsonify(response_data)


#Receiving the login_data credentials
@app.route('/login_data', methods=['POST'])
def login_data():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}
    if not all(isinstance(data.get(key), str) and data[key] for key in ('email', 'password')):
        return jsonify(False), 400
    response_data = search_login_credentials(data['email'], data['password'])
    if response_data:
        session.clear()
        session['email'] = data['email']
        return jsonify(True) 
    return jsonify(False)


#Router to render the index HTML template
@app.route('/')
def index_page():
    return render_template('index.html')


#Router to render the Main Quiz HTML template
@app.route('/quiz_html')
def quix_page():
    if 'email' not in session:
        return redirect(url_for('index_page'))
    return render_template('quiz.html')


#Router to stream video frames
@app.route('/video_feed')
def video_feed():
    if 'email' not in session:
        return jsonify(error='Login required'), 401
    return Response(main.proctoringAlgo(), mimetype='multipart/x-mixed-replace; boundary=frame')


#Router to stop the camera and flask server
@app.route('/stop_camera', methods=['POST'])
def stop_camera():
    if 'email' not in session:
        return jsonify(error='Login required'), 401
    main.stop_proctoring()
    print('Camera and Server stopping.....')
    return jsonify({"message": "Camera stopped"})

@app.route('/leaderboard')
def leaderboard():
    if 'email' not in session:
        return redirect(url_for('index_page'))
    log_data = []
    mouth_open_count = 0
    mouth_close_count = 0
    blink_count = 0
    no_blink_count = 0
    head_up_count = 0
    head_down_count = 0

    try:
        activity_path = os.path.join(app.root_path, "activity.txt")
        with open(activity_path, 'r') as file:
            lines = file.readlines()
            for line in lines:
                try:
                    entry = ast.literal_eval(line.strip())
                    time = entry[0] if entry else "N/A"

                    # Prepare default values
                    face_status = entry[1] if len(entry) > 1 else "-"
                    eye_activity = "-"
                    mouth = "-"
                    confidence = "-"
                    head_direction = "-"

                    for item in entry:
                        if isinstance(item, str):
                            if 'Blink count' in item:
                                blink_count += 1
                                eye_activity = item
                            elif item == 'No Blink':
                                no_blink_count += 1
                                eye_activity = item
                            elif item == 'Mouth Open':
                                mouth_open_count += 1
                                mouth = 'Open'
                            elif item == 'Mouth Close':
                                mouth_close_count += 1
                                mouth = 'Close'
                            elif item == 'Head Up':
                                head_up_count += 1
                                head_direction = 'Head Up'
                            elif item == 'Head Down':
                                head_down_count += 1
                                head_direction = 'Head Down'
                        elif isinstance(item, list):
                            confidence = ', '.join(f"{label}: {conf:.2f}" for label, conf in item) if item else "-"
                    
                    log_data.append({
                        'Time': time,
                        'Face': face_status,
                        'Eye Activity': eye_activity,
                        'Mouth': mouth,
                        'Confidence': confidence,
                        'Head Direction': head_direction
                    })

                except Exception as e:
                    print(f"Skipping line due to parse error: {e}")

    except Exception as e:
        print(f"Error reading log file: {e}")

    summary = {
        'total_entries': len(log_data),
        'mouth_open_count': mouth_open_count,
        'mouth_close_count': mouth_close_count,
        'blink_count': blink_count,
        'no_blink_count': no_blink_count,
        'head_up_count': head_up_count,
        'head_down_count': head_down_count
    }

    return render_template('leaderboard.html', log_data=log_data, summary=summary)

#main function
if __name__ == "__main__":
    print("Starting the Python Flask Server.....")
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True)
