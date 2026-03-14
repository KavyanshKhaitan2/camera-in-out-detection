import cv2
import time

credentials = {
    # "tailoring": {
    #     "ip": "192.168.2.72",
    #     "password": "FAKWZW",
    # },
    # "rh2_back": {
    #     "ip": "192.168.2.121",
    #     "password": "YZGZDX",
    # },
    # "rh_back": {
    #     "ip": "192.168.2.162",
    #     "password": "IUCNTU",
    # },
    "rh_front": {
        "ip": "192.168.2.62",
        "password": "",
    },
    "passage": {
        "ip": "192.168.2.109",
        "password": "PRWJIC",
    },
}

video_streams: dict[str, cv2.VideoCapture] = {}


print(f"Initialising video streams... (0/{len(credentials)} done)", end="\r")
for i, stream_name in enumerate(credentials):
    ip = credentials[stream_name]["ip"]
    password = credentials[stream_name]["password"]
    video_streams[stream_name] = cv2.VideoCapture(
        f"rtsp://admin:{password}@{ip}/h264_stream"
    )
    print(
        f"Initialising video streams... {stream_name} ({i + 1}/{len(credentials)} done) {' ' * 10}",
        end="\r",
    )
print()


capture = video_streams["passage"]
output_filename = "output/passage.avi"
fps = 15  # standard
width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

fourcc = cv2.VideoWriter_fourcc(*"XVID")
out = cv2.VideoWriter(output_filename, fourcc, fps, (width, height))


while True:
    ret, frame = capture.read()
    out.write(frame)
    try:
        cv2.imshow("Video", frame)
    except Exception:
        ...
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

for video_stream in video_streams.values():
    video_stream.release()
cv2.destroyAllWindows()
