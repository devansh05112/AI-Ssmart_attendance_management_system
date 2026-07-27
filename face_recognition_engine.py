import cv2
import face_recognition
import numpy as np
import pickle
import os
import time
from datetime import datetime
from database.db import get_connection


# -------------------------------
# LOAD ALL ENCODINGS
# -------------------------------

def load_encodings():

    known_encodings = []
    known_ids = []

    folder = "static/encodings"

    if not os.path.exists(folder):
        return known_encodings, known_ids

    for file in os.listdir(folder):

        if file.endswith(".pkl"):

            with open(os.path.join(folder, file), "rb") as f:

                data = pickle.load(f)

                known_encodings.append(data["encoding"])
                known_ids.append(data["student_id"])

    return known_encodings, known_ids


# -------------------------------
# GET STUDENT DETAILS
# -------------------------------

def get_student(student_id):

    conn = get_connection()

    student = conn.execute(
        """
        SELECT
            id,
            roll_no,
            name,
            department,
            course,
            year
        FROM students
        WHERE id=?
        """,
        (student_id,)
    ).fetchone()

    conn.close()

    return student


# -------------------------------
# MARK ATTENDANCE
# -------------------------------

def mark_attendance(student_id):

    conn = get_connection()

    today = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M:%S")

    check = conn.execute(
        """
        SELECT id
        FROM attendance
        WHERE student_id=? AND date=?
        """,
        (
            student_id,
            today
        )
    ).fetchone()

    if check:

        conn.close()
        return False


    conn.execute(
        """
        INSERT INTO attendance
        (
            student_id,
            date,
            time,
            status
        )

        VALUES(?,?,?,?)
        """,
        (
            student_id,
            today,
            current_time,
            "Present"
        )
    )

    conn.commit()
    conn.close()

    return True


# -------------------------------
# CONFIDENCE CALCULATION
# -------------------------------

def face_confidence(face_distance):

    confidence = (1 - face_distance) * 100

    if confidence < 0:
        confidence = 0

    if confidence > 100:
        confidence = 100

    return round(confidence, 2)


# -------------------------------
# DRAW TEXT BOX
# -------------------------------

def draw_text(frame, text, x, y, color=(0,255,0)):

    cv2.rectangle(
        frame,
        (x, y-25),
        (x+260, y+10),
        (0,0,0),
        -1
    )

    cv2.putText(
        frame,
        text,
        (x+5, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        color,
        2
    )

# -------------------------------
# LIVE FACE RECOGNITION
# -------------------------------

def start_recognition():

    print("Loading face encodings...")

    known_encodings, known_ids = load_encodings()

    if len(known_encodings) == 0:
        print("No face encodings found.")
        return


    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Could not open camera.")
        return


    attendance_done = False
    success_time = None


    while True:

        success, frame = camera.read()

        if not success:
            break


        small_frame = cv2.resize(
            frame,
            (0, 0),
            fx=0.25,
            fy=0.25
        )


        rgb_small = cv2.cvtColor(
            small_frame,
            cv2.COLOR_BGR2RGB
        )


        face_locations = face_recognition.face_locations(
            rgb_small
        )


        face_encodings = face_recognition.face_encodings(
            rgb_small,
            face_locations
        )


        # Current Date & Time
        current_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

        cv2.putText(
            frame,
            current_time,
            (15,30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255,255,255),
            2
        )


        for face_encoding, face_location in zip(
            face_encodings,
            face_locations
        ):

            matches = face_recognition.compare_faces(
                known_encodings,
                face_encoding,
                tolerance=0.50
            )

            face_distances = face_recognition.face_distance(
            known_encodings,
            face_encoding
            )

            if len(face_distances) == 0:
                continue

            best_match = np.argmin(face_distances)


            best_match = np.argmin(face_distances)


            top, right, bottom, left = face_location

            top *= 4
            right *= 4
            bottom *= 4
            left *= 4


            if matches[best_match]:

                student_id = known_ids[best_match]

                student = get_student(student_id)

                if student is None:
                    print(f"Warning: Student ID {student_id} not found in database.")
                    continue

                confidence = face_confidence(
                    face_distances[best_match]
                )

                name = student["name"]
                roll = student["roll_no"]


                cv2.rectangle(
                    frame,
                    (left, top),
                    (right, bottom),
                    (0,255,0),
                    3
                )


                draw_text(
                    frame,
                    f"Name : {name}",
                    left,
                    bottom+30
                )


                draw_text(
                    frame,
                    f"Roll : {roll}",
                    left,
                    bottom+60
                )


                draw_text(
                    frame,
                    f"Confidence : {confidence}%",
                    left,
                    bottom+90
                )


                if not attendance_done:

                    inserted = mark_attendance(student_id)

                    attendance_done = True

                    success_time = time.time()


                    if inserted:

                        print(
                            f"Attendance Marked -> {name}"
                        )

                    else:

                        print(
                            f"{name} already marked today."
                        )

            else:

                cv2.rectangle(
                    frame,
                    (left, top),
                    (right, bottom),
                    (0,0,255),
                    3
                )


                draw_text(
                    frame,
                    "Unknown Face",
                    left,
                    bottom+30,
                    (0,0,255)
                )



        # Show success message for 2 seconds
        if attendance_done:

            cv2.rectangle(
                frame,
                (20, 50),
                (430, 120),
                (0, 180, 0),
                -1
            )

            cv2.putText(
                frame,
                "Attendance Marked Successfully!",
                (35, 95),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )

            if time.time() - success_time >= 2:
                break


        cv2.imshow(
            "AI Attendance System",
            frame
        )


        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break


    camera.release()

    cv2.destroyAllWindows()

    print("Recognition stopped.")