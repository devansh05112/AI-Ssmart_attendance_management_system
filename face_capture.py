import cv2
import os
import time


def capture_face(student_id):

    save_path = os.path.join(
        "static",
        "faces",
        str(student_id)
    )

    os.makedirs(save_path, exist_ok=True)


    camera = cv2.VideoCapture(0)


    if not camera.isOpened():
        print("Camera not detected")
        return False


    window_name = "Face Capture - Press Q to Exit"

    cv2.namedWindow(
        window_name,
        cv2.WINDOW_NORMAL
    )

    cv2.resizeWindow(
        window_name,
        800,
        600
    )


    face_detector = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )


    count = 0
    last_capture_time = 0

    capture_delay = 0.5   # half second delay


    while True:


        success, frame = camera.read()


        if not success:
            break



        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )


        faces = face_detector.detectMultiScale(
            gray,
            1.3,
            5
        )


        for (x,y,w,h) in faces:


            cv2.rectangle(
                frame,
                (x,y),
                (x+w,y+h),
                (0,255,0),
                2
            )


            current_time = time.time()


            if (
                current_time - last_capture_time > capture_delay
                and count < 30
            ):

                face = frame[y:y+h, x:x+w]


                file_path = os.path.join(
                    save_path,
                    f"{count}.jpg"
                )


                cv2.imwrite(
                    file_path,
                    face
                )


                count += 1

                last_capture_time = current_time



        cv2.putText(
            frame,
            f"Captured: {count}/30",
            (20,40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,0),
            2
        )


        cv2.imshow(
            window_name,
            frame
        )


        if count >= 30:
            break


        if cv2.waitKey(1) & 0xFF == ord("q"):
            break



    camera.release()

    cv2.destroyAllWindows()


    return count >= 10