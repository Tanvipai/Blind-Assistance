def get_direction(frame_width, x1, x2):
    center_x = (x1 + x2) // 2

    if center_x < frame_width * 0.33:
        return "left"
    elif center_x > frame_width * 0.66:
        return "right"
    else:
        return "center"


def get_distance(y1, y2, frame_height):
    box_height = y2 - y1
    ratio = box_height / frame_height

    if ratio > 0.55:
        return "very close"
    elif ratio > 0.35:
        return "close"
    elif ratio > 0.2:
        return "medium"
    else:
        return "far"

