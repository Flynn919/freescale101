import os
import re
import cv2
import json
import glob
from paddlex import create_pipeline
from openai import OpenAI

# 初始化 OpenAI 客户端（适配百度 AI Studio）
client = OpenAI(
    api_key="24c0a078317579fb0a0ca8056e5e13113b6bf227",  # 安全起见推荐使用环境变量
    base_url="https://aistudio.baidu.com/llm/lmapi/v3",
)

# OCR 初始化（只需初始化一次）
ocr_pipeline = create_pipeline(pipeline="OCR")

# 设置保存路径
save_path1 = "/home/jetson/Desktop/shibie/yibaocuntupian"
ocr_output_path1 = "/home/jetson/Desktop/shibie/output"
save_path2 = "/home/jetson/Desktop/huidawenti/yibaocuntupian"
ocr_output_path2 = "/home/jetson/Desktop/huidawenti/output"

# 创建目录
os.makedirs(save_path1, exist_ok=True)
os.makedirs(ocr_output_path1, exist_ok=True)
os.makedirs(save_path2, exist_ok=True)
os.makedirs(ocr_output_path2, exist_ok=True)

def call_large_model(question: str, options: list) -> str:
    """
    调用大模型判断选择题的正确答案
    返回：a / b / c / d 或 'e'（表示错误）
    """
    try:
        options_str = ",".join(options)
        prompt = f"""
这是一个 OCR 识别出来的问题和答案，可能会有识别错误，你需要自己猜测修正。
你只需要按照答案的顺序输出 abcd 表示第 1、2、3、4 个答案。
例如你选择第三个答案，那你只能输出 c。

问题：{question}
{options_str}
"""

        response = client.chat.completions.create(
            messages=[
                {'role': 'system', 'content': '你是一个擅长纠正 OCR 识别错误并从中判断正确答案的智能助手。只返回你选择的答案编号（a/b/c/d），不解释。'},
                {'role': 'user', 'content': prompt}
            ],
            model="ernie-4.0-turbo-8k",
        )

        answer = response.choices[0].message.content.strip().lower()
        if answer in ['a', 'b', 'c', 'd']:
            return answer
        return 'e'

    except Exception as e:
        print(f"[ERROR] 调用大模型失败：{e}")
        return 'e'

def get_next_image_index_rw1(path):
    existing_files = os.listdir(path)
    numbers = []
    for filename in existing_files:
        match = re.match(r"(\d+)\.jpg", filename)
        if match:
            numbers.append(int(match.group(1)))
    return max(numbers) + 1 if numbers else 1

def get_next_image_index_rw2(path):
    existing_files = os.listdir(path)
    numbers = []
    for filename in existing_files:
        match = re.match(r"(\d+)\.jpg", filename)
        if match:
            numbers.append(int(match.group(1)))
    return max(numbers) + 1 if numbers else 1

def process_frame_with_ocr(frame):
    image_index = get_next_image_index_rw1(save_path1)
    image_filename = os.path.join(save_path1, f"{image_index}.jpg")

    # 保存图像
    cv2.imwrite(image_filename, frame)
    print(f"[INFO] 已保存图片：{image_filename}")

    # OCR 识别
    try:
        output = ocr_pipeline.predict(input=image_filename)
        if not output:
            print("[INFO] OCR 没有识别出任何内容。")
            return 0

        for res in output:
            res.print()
            res.save_to_img(save_path=ocr_output_path1)
            res.save_to_json(save_path=ocr_output_path1)

        print("[INFO] OCR 识别完成，结果保存至 ./output/")
        return 1
    except Exception as e:
        print(f"[ERROR] OCR 识别失败：{e}")
        return 0

def parse_ocr_and_calculate_bmi(json_folder):
    json_files = sorted(glob.glob(os.path.join(json_folder, "*.json")), key=os.path.getmtime)
    if not json_files:
        print("[WARNING] 未找到 OCR JSON 文件。")
        return 'e'  # 返回错误标记

    latest_file = json_files[-1]
    print(f"[INFO] 正在处理 OCR JSON 文件：{latest_file}")

    try:
        with open(latest_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        text_lines = data.get("rec_texts", [])
        sex, age, height_cm, weight_kg = None, None, None, None
        print(text_lines)
        for line in text_lines:
            if "男" in line:
                sex = "男"
            elif "女" in line:
                sex = "女"

            age_match = re.search(r"(\d+)\s*岁", line)
            if age_match:
                age = int(age_match.group(1))

            height_match = re.search(r"(\d+)\s*cm", line)
            if height_match:
                height_cm = int(height_match.group(1))

            weight_match = re.search(r"(\d+)\s*kg", line)
            if weight_match:
                weight_kg = int(weight_match.group(1))

        if None in (height_cm, weight_kg):
            print("[ERROR] 无法提取完整的身高或体重信息，无法计算 BMI")
            return 'e'  # 返回错误标记

        height_m = height_cm / 100.0
        bmi = weight_kg / (height_m ** 2)

        print("========== OCR 信息回显 ==========")
        print(f"性别：{sex if sex else '未知'}")
        print(f"年龄：{age if age else '未知'}")
        print(f"身高：{height_cm} cm")
        print(f"体重：{weight_kg} kg")
        print(f"BMI：{bmi:.2f}")
        print("==================================")

        return bmi  # 成功返回 BMI 值

    except Exception as e:
        print(f"[ERROR] JSON 解析失败：{e}")
        return 'e'  # 异常也返回错误标记

def box_top(box):
    return min(p[1] for p in box)

def box_left(box):
    return min(p[0] for p in box)

def sort_by_position(dt_polys, rec_text):
    indexed = list(zip(dt_polys, rec_text))
    return sorted(indexed, key=lambda x: box_top(x[0]))

def cluster_text_by_position(dt_polys, rec_text, y_threshold=25):
    lines = []
    current_line = []
    last_y = None

    sorted_items = sort_by_position(dt_polys, rec_text)

    for box, text in sorted_items:
        y = box_top(box)
        if last_y is None or abs(y - last_y) <= y_threshold:
            current_line.append((box, text))
        else:
            lines.append(current_line)
            current_line = [(box, text)]
        last_y = y
    if current_line:
        lines.append(current_line)
    return lines

def split_options_by_horizontal_gap(answer_group, gap_threshold=10):
    answer_group.sort(key=lambda x: box_left(x[0]))

    options = []
    current_option = answer_group[0][1]
    last_left = box_left(answer_group[0][0])

    for poly, text in answer_group[1:]:
        cur_left = box_left(poly)
        if cur_left - last_left > gap_threshold:
            options.append(current_option)
            current_option = text
        else:
            current_option += text
        last_left = cur_left
    options.append(current_option)

    return options

def extract_question_and_options(lines):
    question_lines = []
    answer_groups = []

    all_tops = [box_top(line[0][0]) for line in lines if line]
    if not all_tops:
        return {"question":"", "options":[]}
    avg_y = sum(all_tops) / len(all_tops)

    question_lines_raw = [line for line in lines if box_top(line[0][0]) < avg_y]
    answer_lines_raw = [line for line in lines if box_top(line[0][0]) >= avg_y]

    for line in question_lines_raw:
        texts = [t for _, t in line]
        question_lines.append("".join(texts))

    for ans_line in answer_lines_raw:
        options = split_options_by_horizontal_gap(ans_line)
        answer_groups.append(options)

    all_options = []
    for opts in answer_groups:
        all_options.extend(opts)

    return {
        "question": "".join(question_lines),
        "options": all_options
    }

def extract_question_from_frame(frame, conf_threshold=0.9):
    image_index = get_next_image_index_rw2(save_path2)
    image_filename = os.path.join(save_path2, f"{image_index}.jpg")

    # 保存原始图像
    cv2.imwrite(image_filename, frame)
    print(f"[INFO] 已保存图片：{image_filename}")

    try:
        output = ocr_pipeline.predict(input=image_filename)
        if not output:
            print("[INFO] OCR 没有识别出任何内容。")
            return None

        for res in output:
            res.save_to_img(save_path=ocr_output_path2)
            res.save_to_json(save_path=ocr_output_path2)

        json_filename = os.path.join(ocr_output_path2, f"{image_index}_res.json")
        print(f"[INFO] OCR 识别完成，结果保存至 {json_filename}")

        # 读取json并过滤低置信度，提取问题和选项
        with open(json_filename, 'r', encoding='utf-8') as f:
            data = json.load(f)

        filtered_polys = []
        filtered_texts = []

        for poly, text, score in zip(data["dt_polys"], data["rec_texts"], data["rec_scores"]):
            if score >= conf_threshold and text.strip():
                filtered_polys.append(poly)
                filtered_texts.append(text.strip())

        lines = cluster_text_by_position(filtered_polys, filtered_texts)
        result = extract_question_and_options(lines)
        return result

    except Exception as e:
        print(f"[ERROR] OCR 识别失败：{e}")
        return None

def run_bmi_task(frame):
    """
    执行BMI计算任务
    返回: BMI值或'e'(表示错误)
    """
    print("正在执行BMI计算任务")
    result1 = process_frame_with_ocr(frame)
    if result1 == 1:
        print("OCR 已完成")
        bmi_result = parse_ocr_and_calculate_bmi(ocr_output_path1)
        return bmi_result
    else:
        print("OCR 未完成")
        return 'e'

def run_question_task(frame):
    """
    执行选择题识别任务
    返回: 字典包含问题和选项，或None(表示错误)
    """
    print("正在执行大模型选择题任务")
    result = extract_question_from_frame(frame)
    if result:
        print("提取结果：")
        print("问题：", result["question"])
        print("选项：", result["options"])
        # 调用大模型判断答案
        answer = call_large_model(result["question"], result["options"])
        print(f"[模型判断] 正确选项是：{answer}")
        return {
            "question": result["question"],
            "options": result["options"],
            "answer": answer
        }
    else:
        print("提取失败，未能识别问题和选项")
        return None

def run_camera_loop(camera_device="/dev/rui"):
    """
    运行摄像头循环，提供交互式界面
    """
    cap = cv2.VideoCapture(camera_device)
    print("按 'S' 键进行BMI任务，按 'G' 键进行选择题任务")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("无法读取摄像头")
            break

        cv2.imshow("Camera", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('s') or key == ord('S'):
            bmi_result = run_bmi_task(frame)
            if bmi_result == 'e':
                print("未成功计算bmi")
            elif bmi_result < 18.5:
                print("blue")
            elif 18.5 <= bmi_result <= 24:
                print("green")
            elif 24 < bmi_result <= 28:
                print("yellow")
            elif bmi_result > 28:
                print("orange")

        elif key == ord('g') or key == ord('G'):
            run_question_task(frame)
        elif key == ord('q') or key == ord('Q'):
            break
    cap.release()
    cv2.destroyAllWindows()