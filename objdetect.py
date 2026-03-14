import cv2
import ultralytics
from ultralytics import YOLO
from datetime import datetime

print("initialised modules")
# cap = cv2.VideoCapture("rtsp://admin:PRWJIC@192.168.2.109/h264_stream")
cap = cv2.VideoCapture("rtsp://admin:admin123@192.168.2.240/cam/realmonitor?channel=1&subtype=0")
# cap = cv2.VideoCapture("rtsp://admin:admin123@192.168.2.240:80//mnt/dvr/2026-03-13/0/dav/12/0/1/16993/12.00.00-13.00.01[R][0@0][0].dav?tokenpwd=")
# cap = cv2.VideoCapture("./output/passage.avi")
print("video capture feed loaded")
model = YOLO("yolo11m.pt")
print("model loaded")

last_image_people = []

while True:
    ret, frame = cap.read()
    frame = cv2.resize(frame, (1980, 1080), interpolation=cv2.INTER_AREA)
    results:list[ultralytics.engine.results.Results] = model(frame, verbose=False)
    if not ret:
        break
    image = frame
    # image = results[0].plot()

    inactive_color = (64, 64, 64)

    current_image_people = []
    
    for box in results[0].boxes:
        color = (0, 0, 255)
        conf = box.conf[0].item()
        cls_idx = box.cls[0].item()
        cls_name = model.names[int(cls_idx)]
        
        if cls_name != "person":
            continue
        coords = box.xyxy[0].tolist() # [x1, y1, x2, y2]
        coords = [round(x) for x in coords]
        if coords[0] < 5: # filter objects too much on left
            color = inactive_color
        if coords[3] > 1000: # filter objects too low
            color = inactive_color
        
        if color != inactive_color:
            current_image_people.append([conf, coords, None])
        
        image = cv2.putText(image, f"{conf:.2f}", (coords[0], coords[1]+25), 0, 1, color, 2)
        image = cv2.rectangle(image, (coords[0], coords[1]), (coords[2], coords[3]), color, 2)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
    
    # Process last_image_people and current_image_people
    for current_i, (current_conf, current_coord, other_current_data) in enumerate(current_image_people):
        current_x1, current_y1, current_x2, current_y2 = current_coord
        found = False
        for last_i, (last_conf, last_coord, other_last_data) in enumerate(last_image_people):
            # process coords
            last_x1, last_y1, last_x2, last_y2 = last_coord
            
            equal = True
            for i in range(4):
                if abs(current_coord[i] - last_coord[i]) > 50:
                    equal = False
                    break
            if not equal:
                continue

            found = True
            
            current_image_people[current_i][2] = other_last_data
            if current_image_people[current_i][2] is not None:
                current_image_people[current_i][2] += "+"
            
            if current_x1 < 200 and not other_last_data and last_x1 > current_x1:
                print(f"[{datetime.now().isoformat()}] A person went outside!!!")
                current_image_people[current_i] = list(current_image_people[current_i])
                current_image_people[current_i][2] = 'went outside'
            
            text = ""
            avg_last_x = (last_x1 + last_x2) / 2
            avg_current_x = (current_x1 + current_x2) / 2
            avg_last_y = (last_y1 + last_y2) / 2
            avg_current_y = (current_y1 + current_y2) / 2
            if abs(avg_current_x - avg_last_x) > 2:
                if avg_last_x > avg_current_x:
                    text += "moved right "
                else:
                    text += "moved left "
            if abs(avg_current_y - avg_last_y) > 2:
                if avg_last_y > avg_current_y:
                    text += "moved down "
                else:
                    text += "moved up "
            image = cv2.putText(image, text, (current_x1, current_y1+50), 0, 1, (0, 0, 255), 2)

        if not found:
            if current_x1 < 200:
                print(f"[{datetime.now().isoformat()}] A person entered")
                current_image_people[current_i][2] = 'entered'
    cv2.imshow("Capture", image)
    
    last_image_people = current_image_people
    
    
cap.release()
cv2.destroyAllWindows()