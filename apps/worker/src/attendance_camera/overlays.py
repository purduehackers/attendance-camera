"""Shared overlays for live in-memory previews and explicitly requested still exports."""

import cv2


def annotate(frame, calibration, boxes=(), centers=(), calibrated=False, width=1200):
    height, original_width = frame.shape[:2]
    image = cv2.resize(frame, (width, max(1, round(height * width / original_width))))
    h, w = image.shape[:2]
    c = calibration
    a = (round(c.x_min * w), round(c.y_min * h))
    b = (round(c.x_max * w), round(c.y_max * h))
    cyan, yellow, green = (240, 215, 50), (50, 202, 255), (130, 255, 80)

    def badge(text, left, baseline, color):
        scale = 0.65 * width / 1000
        (tw, th), base = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, 1)
        left = min(max(0, left), max(0, w - tw - 10))
        baseline = min(max(th + 5, baseline), h - base - 5)
        cv2.rectangle(image, (left, baseline - th - 5),
                      (left + tw + 10, baseline + base + 5), (24, 24, 24), -1)
        cv2.putText(image, text, (left + 5, baseline), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, color, 1, cv2.LINE_AA)

    cv2.rectangle(image, a, b, cyan, 2)
    label = "Doorway (calibrated)" if calibrated else "Doorway (provisional)"
    badge(label, a[0] + 4, a[1] + round(width * 0.022), cyan)
    for offset in (-c.deadband, 0, c.deadband):
        if c.axis == "y":
            line = round((c.y_min + (c.position + offset) * (c.y_max - c.y_min)) * h)
            p, q = (a[0], line), (b[0], line)
        else:
            line = round((c.x_min + (c.position + offset) * (c.x_max - c.x_min)) * w)
            p, q = (line, a[1]), (line, b[1])
        if offset == 0:
            cv2.line(image, p, q, yellow, 2)
        elif c.axis == "y":
            for start in range(p[0], q[0], 16):
                cv2.line(image, (start, line), (min(start + 8, q[0]), line), yellow, 1)
        else:
            for start in range(p[1], q[1], 16):
                cv2.line(image, (line, start), (line, min(start + 8, q[1])), yellow, 1)
    for x1, y1, x2, y2, score, label in boxes:
        left, top = round(x1 * w), round(y1 * h)
        cv2.rectangle(image, (left, top), (round(x2 * w), round(y2 * h)), green, 2)
        baseline = max(top + round(width * 0.025), a[1] + round(width * 0.06))
        badge(f"{label} {score:.0%}", left + 4, baseline, green)
    for _, x, y in centers:
        cv2.circle(image, (round(x * w), round(y * h)), 4, green, -1)
    return image
