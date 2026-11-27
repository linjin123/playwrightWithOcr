from PIL import Image, ImageDraw
import numpy as np, cv2
from paddleocr import PaddleOCR

# 造一张干净的大字中文图，排除"小字/背景"干扰
# test = Image.new("RGB", (600, 120), "white")
# result = ocr.ocr(image_path, cls=True)
# ImageDraw.Draw(test).text((20, 40), "中文测试ABC123", fill="black")
# test_np = cv2.cvtColor(np.array(test), cv2.COLOR_RGB2BGR)
# ocr = PaddleOCR(use_textline_orientation=True, lang='ch',enable_mkldnn=False)
ocr = PaddleOCR(
    use_textline_orientation=False, # 水平文字建议关掉，减少干扰
    lang='ch',
    enable_mkldnn=False,
    # text_det_limit_type='min',        # 关键：改为 min
    text_det_limit_side_len=99999,  # 强制不缩小图片
    text_det_limit_type="max",
    use_doc_unwarping=False,# 按最长边算
    text_det_box_thresh=0.7
)

image = cv2.imdecode(np.fromfile(r"C:\Users\linjin\Pictures\test.png", np.uint8), cv2.IMREAD_COLOR)

target_text = "激活"
boxes = []
if isinstance(image, Image.Image):
    image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
result = ocr.predict(image)

if not result or not result[0]:
    pass
# 过滤掉空结果

# PaddleOCR 2.x
# for line in result[0]:
#     if line:
#         box, (text, confidence) = line
#         boxes.append({
#             'box': box,          # 四个角坐标
#             'text': text,
#             'confidence': confidence
#         })
# PaddleOCR 3.x
if not isinstance(result[0], dict):
    pass
texts = result[0].get("rec_texts", [])
scores = result[0].get("rec_scores", [])
rects = result[0].get("rec_boxes", [])  # 优先用矩形框
polys = result[0].get("rec_polys") or result[0].get("dt_polys", [])  # 备用：四点坐标
img_pil = Image.open(r"C:\Users\linjin\Pictures\test.png")
draw = ImageDraw.Draw(img_pil)
for i, text in enumerate(texts):
    score = float(scores[i]) if i < len(scores) else 0.0

    # 1. 统一获取原始长框的坐标
    if i < len(polys):
        points = polys[i]
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        orig_x1, orig_y1, orig_x2, orig_y2 = (min(xs), min(ys), max(xs), max(ys))
    else:
        continue

    # 2. 判断目标文本是否存在于当前识别结果中
    if target_text in text:
        if text == target_text:
            # 如果完全匹配（例如识别出来只有“激活”两个字），直接使用原框
            x1, y1, x2, y2 = int(orig_x1), int(orig_y1), int(orig_x2), int(orig_y2)
            final_text = target_text
        else:
            # 如果长文本包含目标文本（例如 "查看 修改 激活" 或 "查看修改激活"）
            total_width = orig_x2 - orig_x1
            total_len = len(text)

            # 计算目标文本在长字符串中的位置
            start_idx = text.find(target_text)
            end_idx = start_idx + len(target_text)

            # 👇 核心修复：x2 必须基于原始 orig_x1 去加偏移量，千万不能用被覆盖后的 x1
            target_x1 = orig_x1 + (start_idx / total_len) * total_width
            target_x2 = orig_x1 + (end_idx / total_len) * total_width

            x1 = int(target_x1)
            y1 = int(orig_y1)
            x2 = int(target_x2)
            y2 = int(orig_y2)
            final_text = target_text

            print(f"拆分长文本: '{text}' -> 定位到 '{target_text}' 坐标: ({x1}, {y1}, {x2}, {y2})")

        # 3. 画矩形框（绿色）
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)

        # 4. 画文字提示（红色，放在框上方）
        cv2.putText(image, final_text, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1)

        # 5. 👇 强烈建议：画出要点击的中心点（红色实心圆），方便肉眼确认是否点准了
        center_x = int((x1 + x2) / 2)
        center_y = int((y1 + y2) / 2)
        cv2.circle(image, (center_x, center_y), 4, (0, 0, 255), -1)
        print(f" >>> 计算出的点击中心点: ({center_x}, {center_y})")
        Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB)).show()
