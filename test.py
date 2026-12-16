from ultralytics import YOLO

model = YOLO("yolov8n.pt")
model.export(format="engine", half=True, device=0)  # writes yolov8n.engine