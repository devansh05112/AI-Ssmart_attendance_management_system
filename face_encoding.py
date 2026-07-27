import face_recognition
import os
import pickle


def create_encoding(student_id):

    face_folder = os.path.join(
        "static",
        "faces",
        str(student_id)
    )


    encoding_folder = os.path.join(
        "static",
        "encodings"
    )


    os.makedirs(
        encoding_folder,
        exist_ok=True
    )


    encodings = []


    if not os.path.exists(face_folder):
        print("Face folder not found")
        return False



    for image_name in os.listdir(face_folder):

        image_path = os.path.join(
            face_folder,
            image_name
        )


        image = face_recognition.load_image_file(
            image_path
        )


        face_locations = face_recognition.face_locations(
            image
        )


        face_encoding = face_recognition.face_encodings(
            image,
            face_locations
        )


        if face_encoding:

            encodings.append(
                face_encoding[0]
            )


            print(
                image_name,
                "encoded"
            )


    if len(encodings) == 0:

        print("No face found")
        return False



    data = {

        "student_id": student_id,

        "encoding": encodings[0]

    }



    file_path = os.path.join(
        encoding_folder,
        f"{student_id}.pkl"
    )


    with open(
        file_path,
        "wb"
    ) as file:

        pickle.dump(
            data,
            file
        )


    print("Encoding saved:", file_path)


    return True