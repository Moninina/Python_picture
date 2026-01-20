import os
from tkinter import filedialog
import cv2
import numpy as np
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QFileDialog, QPushButton, QLabel, QVBoxLayout, QWidget,
    QSlider, QFormLayout, QInputDialog, QDialog, QDialogButtonBox, QSpinBox, QHBoxLayout,
    QScrollArea
)
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import Qt


class VideoFrameExtractorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("视频处理")
        self.setGeometry(100, 100, 1400, 900)

        self.video_path = None
        self.output_folder = None
        self.frames = []
        self.current_image_index = -1
        self.hue_min = 0
        self.hue_max = 179
        self.sat_min = 0
        self.sat_max = 255
        self.val_min = 0
        self.val_max = 255

        self.init_ui()

    def init_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        main_layout = QVBoxLayout(self.central_widget)

        # 顶部功能按钮行
        top_button_layout = QHBoxLayout()
        self.select_button = QPushButton("选择视频文件")
        self.select_button.clicked.connect(self.select_video_file)
        self.select_button.setMinimumHeight(35)
        self.select_button.setStyleSheet("font-size: 30px;")
        self.save_button = QPushButton("保存图片")
        self.save_button.clicked.connect(self.extract_frames)
        self.save_button.setMinimumHeight(35)
        self.save_button.setStyleSheet("font-size: 30px;")
        self.show_button = QPushButton("图像浏览")
        self.show_button.clicked.connect(self.show_images)
        self.show_button.setMinimumHeight(35)
        self.show_button.setStyleSheet("font-size: 30px;")
        top_button_layout.addWidget(self.select_button)
        top_button_layout.addWidget(self.save_button)
        top_button_layout.addWidget(self.show_button)
        main_layout.addLayout(top_button_layout)

        # 信息标签
        self.info_label = QLabel("")
        self.info_label.setStyleSheet("font-size: 25px;")
        main_layout.addWidget(self.info_label)

        # 主要内容区域：左侧控制 + 右侧显示
        content_layout = QHBoxLayout()

        # ===== 左侧控制面板 =====
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_panel.setMaximumWidth(400)

        # HSV 参数输入框标题
        hsv_title = QLabel("HSV 颜色范围调整")
        hsv_title.setStyleSheet("font-weight: bold; font-size: 30px; margin-bottom: 30px;")
        left_layout.addWidget(hsv_title)

        # Hue Min
        hue_min_layout = QHBoxLayout()
        hue_min_label = QLabel("Hue Min (0-179):")
        hue_min_label.setStyleSheet("font-size: 25px;")
        hue_min_label.setMinimumWidth(120)
        self.hue_min_spinbox = QSpinBox()
        self.hue_min_spinbox.setMinimum(0)
        self.hue_min_spinbox.setMaximum(179)
        self.hue_min_spinbox.setValue(0)
        self.hue_min_spinbox.setMinimumHeight(30)
        self.hue_min_spinbox.setStyleSheet("font-size: 25px;")
        self.hue_min_spinbox.valueChanged.connect(self.update_hue_min)
        hue_min_layout.addWidget(hue_min_label)
        hue_min_layout.addWidget(self.hue_min_spinbox)
        left_layout.addLayout(hue_min_layout)

        # Hue Max
        hue_max_layout = QHBoxLayout()
        hue_max_label = QLabel("Hue Max (0-179):")
        hue_max_label.setStyleSheet("font-size: 25px;")
        hue_max_label.setMinimumWidth(120)
        self.hue_max_spinbox = QSpinBox()
        self.hue_max_spinbox.setMinimum(0)
        self.hue_max_spinbox.setMaximum(179)
        self.hue_max_spinbox.setValue(179)
        self.hue_max_spinbox.setMinimumHeight(30)
        self.hue_max_spinbox.setStyleSheet("font-size: 25px;")
        self.hue_max_spinbox.valueChanged.connect(self.update_hue_max)
        hue_max_layout.addWidget(hue_max_label)
        hue_max_layout.addWidget(self.hue_max_spinbox)
        left_layout.addLayout(hue_max_layout)

        # Sat Min
        sat_min_layout = QHBoxLayout()
        sat_min_label = QLabel("Sat Min (0-255):")
        sat_min_label.setStyleSheet("font-size: 25px;")
        sat_min_label.setMinimumWidth(120)
        self.sat_min_spinbox = QSpinBox()
        self.sat_min_spinbox.setMinimum(0)
        self.sat_min_spinbox.setMaximum(255)
        self.sat_min_spinbox.setValue(0)
        self.sat_min_spinbox.setMinimumHeight(30)
        self.sat_min_spinbox.setStyleSheet("font-size: 25px;")
        self.sat_min_spinbox.valueChanged.connect(self.update_sat_min)
        sat_min_layout.addWidget(sat_min_label)
        sat_min_layout.addWidget(self.sat_min_spinbox)
        left_layout.addLayout(sat_min_layout)

        # Sat Max
        sat_max_layout = QHBoxLayout()
        sat_max_label = QLabel("Sat Max (0-255):")
        sat_max_label.setStyleSheet("font-size: 25px;")
        sat_max_label.setMinimumWidth(120)
        self.sat_max_spinbox = QSpinBox()
        self.sat_max_spinbox.setMinimum(0)
        self.sat_max_spinbox.setMaximum(255)
        self.sat_max_spinbox.setValue(255)
        self.sat_max_spinbox.setMinimumHeight(30)
        self.sat_max_spinbox.setStyleSheet("font-size: 25px;")
        self.sat_max_spinbox.valueChanged.connect(self.update_sat_max)
        sat_max_layout.addWidget(sat_max_label)
        sat_max_layout.addWidget(self.sat_max_spinbox)
        left_layout.addLayout(sat_max_layout)

        # Val Min
        val_min_layout = QHBoxLayout()
        val_min_label = QLabel("Val Min (0-255):")
        val_min_label.setStyleSheet("font-size: 25px;")
        val_min_label.setMinimumWidth(120)
        self.val_min_spinbox = QSpinBox()
        self.val_min_spinbox.setMinimum(0)
        self.val_min_spinbox.setMaximum(255)
        self.val_min_spinbox.setValue(0)
        self.val_min_spinbox.setMinimumHeight(30)
        self.val_min_spinbox.setStyleSheet("font-size: 25px;")
        self.val_min_spinbox.valueChanged.connect(self.update_val_min)
        val_min_layout.addWidget(val_min_label)
        val_min_layout.addWidget(self.val_min_spinbox)
        left_layout.addLayout(val_min_layout)

        # Val Max
        val_max_layout = QHBoxLayout()
        val_max_label = QLabel("Val Max (0-255):")
        val_max_label.setStyleSheet("font-size: 25px;")
        val_max_label.setMinimumWidth(120)
        self.val_max_spinbox = QSpinBox()
        self.val_max_spinbox.setMinimum(0)
        self.val_max_spinbox.setMaximum(255)
        self.val_max_spinbox.setValue(255)
        self.val_max_spinbox.setMinimumHeight(30)
        self.val_max_spinbox.setStyleSheet("font-size: 25px;")
        self.val_max_spinbox.valueChanged.connect(self.update_val_max)
        val_max_layout.addWidget(val_max_label)
        val_max_layout.addWidget(self.val_max_spinbox)
        left_layout.addLayout(val_max_layout)

        # 处理按钮
        left_layout.addSpacing(15)
        self.real_time_process_button = QPushButton("实时处理当前图像")
        self.real_time_process_button.setMinimumHeight(45)
        self.real_time_process_button.setStyleSheet("font-size: 30px; font-weight: bold;")
        self.real_time_process_button.clicked.connect(self.process_current_image)
        left_layout.addWidget(self.real_time_process_button)

        self.batch_process_button = QPushButton("批量处理")
        self.batch_process_button.setMinimumHeight(45)
        self.batch_process_button.setStyleSheet("font-size: 30px; font-weight: bold;")
        self.batch_process_button.clicked.connect(self.batch_process)
        left_layout.addWidget(self.batch_process_button)

        left_layout.addStretch()

        # 添加左侧面板到内容布局
        content_layout.addWidget(left_panel, 0)

        # ===== 右侧图像显示区域 =====
        self.image_label = QLabel()
        self.image_label.setMinimumSize(650, 700)
        self.image_label.setStyleSheet("border: 2px solid #999; background-color: #f5f5f5;")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setScaledContents(False)
        placeholder_font = self.image_label.font()
        placeholder_font.setPointSize(13)
        self.image_label.setFont(placeholder_font)
        self.image_label.setText("选择图像后处理结果显示在这里")
        content_layout.addWidget(self.image_label, 1)

        main_layout.addLayout(content_layout)

    def update_hue_min(self):
        self.hue_min = self.hue_min_spinbox.value()
        self.process_current_image()

    def update_hue_max(self):
        self.hue_max = self.hue_max_spinbox.value()
        self.process_current_image()

    def update_sat_min(self):
        self.sat_min = self.sat_min_spinbox.value()
        self.process_current_image()

    def update_sat_max(self):
        self.sat_max = self.sat_max_spinbox.value()
        self.process_current_image()

    def update_val_min(self):
        self.val_min = self.val_min_spinbox.value()
        self.process_current_image()

    def update_val_max(self):
        self.val_max = self.val_max_spinbox.value()
        self.process_current_image()

    def process_current_image(self):
        if self.current_image_index == -1:
            self.info_label.setText("没有选择图像")
            return

        image_path = self.frames[self.current_image_index]
        img = cv2.imread(image_path)
        if img is None:
            self.info_label.setText("无法加载图像")
            return

        imgHsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        lower = np.array([self.hue_min, self.sat_min, self.val_min])
        upper = np.array([self.hue_max, self.sat_max, self.val_max])
        mask = cv2.inRange(imgHsv, lower, upper)
        result = cv2.bitwise_and(img, img, mask=mask)

        # Apply alpha channel for transparency
        if result.shape[2] == 3:
            alpha_channel = np.ones((result.shape[0], result.shape[1]), dtype=result.dtype) * 255
            image = np.dstack((result, alpha_channel))

            b, g, r, a = cv2.split(image)
            black_mask = (b == 0) & (g == 0) & (r == 0)
            a[black_mask] = 0
            result_image = cv2.merge([b, g, r, a])
        else:
            result_image = result

        # Convert result_image to QImage for display
        if len(result_image.shape) == 3 and result_image.shape[2] == 4:
            height, width = result_image.shape[:2]
            # Resize for display if too large
            if width > 650 or height > 700:
                scale = min(650.0 / width, 700.0 / height)
                new_width = int(width * scale)
                new_height = int(height * scale)
                result_image = cv2.resize(result_image, (new_width, new_height))
                height, width = result_image.shape[:2]

            bytes_per_line = 4 * width
            q_image = QImage(result_image.data, width, height, bytes_per_line, QImage.Format_RGBA8888)
        else:
            height, width = result_image.shape[:2]
            # Resize for display if too large
            if width > 650 or height > 700:
                scale = min(650.0 / width, 700.0 / height)
                new_width = int(width * scale)
                new_height = int(height * scale)
                result_image = cv2.resize(result_image, (new_width, new_height))
                height, width = result_image.shape[:2]

            bytes_per_line = 3 * width
            # Convert BGR to RGB for display
            result_image_rgb = cv2.cvtColor(result_image, cv2.COLOR_BGR2RGB)
            q_image = QImage(result_image_rgb.data, width, height, bytes_per_line, QImage.Format_RGB888)

        pixmap = QPixmap.fromImage(q_image)
        # 使用与show_images()相同的缩放方式
        scaled_pixmap = pixmap.scaledToHeight(650, Qt.SmoothTransformation)
        self.image_label.setPixmap(scaled_pixmap)
        self.info_label.setText(f"已显示第 {self.current_image_index} 张图像的处理结果")

    def select_video_file(self):
        self.video_path, _ = QFileDialog.getOpenFileName(self, "选择视频文件", "", "视频文件 (*.mp4 *.avi *.mov)")
        if self.video_path:
            cap = cv2.VideoCapture(self.video_path)
            if not cap.isOpened():
                self.info_label.setText("无法打开视频文件")
                return

            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps

            self.info_label.setText(f"时长: {duration:.2f} 秒\n总帧数: {total_frames}\n帧率: {fps:.2f} FPS")
            cap.release()
        else:
            self.info_label.setText("没有选择视频文件")

    def extract_frames(self):
        if not self.video_path:
            self.info_label.setText("没有选择视频文件")
            return

        num_frames, ok = QInputDialog.getInt(self, "输入期望保存图片", "输入期望保存的图片数量:", 10, 1, 1000)
        if not ok:
            return

        self.output_folder = QFileDialog.getExistingDirectory(self, "选择保存文件夹")
        if not self.output_folder:
            return

        cap = cv2.VideoCapture(self.video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        interval = max(1, int(total_frames / num_frames))

        frame_count = 0
        extracted_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_count % interval == 0:
                filename = os.path.join(self.output_folder, f"frame_{extracted_count:04d}.png")
                cv2.imwrite(filename, frame)
                self.frames.append(filename)
                extracted_count += 1

            frame_count += 1
        cap.release()
        self.info_label.setText(f"得到图片数: {extracted_count}")

    def show_images(self):
        if not self.frames:
            self.info_label.setText("没有图像存在")
            return

        image_index, ok = QInputDialog.getInt(self, "图像浏览", f"输入图像序号 (0-{len(self.frames) - 1}):", 0, 0,
                                              len(self.frames) - 1)
        if not ok or not (0 <= image_index < len(self.frames)):
            self.info_label.setText("不存在")
            return

        self.current_image_index = image_index
        image_path = self.frames[self.current_image_index]

        image = QImage(image_path)
        if image.isNull():
            self.info_label.setText("无法加载图像")
            return

        # 显示原始图像到右侧面板
        pixmap = QPixmap.fromImage(image)
        # 缩放以适应显示区域
        scaled_pixmap = pixmap.scaledToHeight(650, Qt.SmoothTransformation)
        self.image_label.setPixmap(scaled_pixmap)
        self.info_label.setText(f"已加载第 {self.current_image_index} 张图像")

    def batch_process(self):
        if not self.frames:
            self.info_label.setText("没有图像存在")
            return

        if self.current_image_index == -1:
            self.info_label.setText("没有选择图像")
            return

        self.output_folder = filedialog.askdirectory(title="选择保存文件夹")
        if not self.output_folder:
            self.info_label.setText("未选择保存文件夹")
            return

        for i, image_path in enumerate(self.frames):
            img = cv2.imread(image_path)
            if img is None:
                continue

            imgHsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            lower = np.array([self.hue_min, self.sat_min, self.val_min])
            upper = np.array([self.hue_max, self.sat_max, self.val_max])
            mask = cv2.inRange(imgHsv, lower, upper)
            result = cv2.bitwise_and(img, img, mask=mask)

            # Apply alpha channel for transparency
            if result.shape[2] == 3:
                alpha_channel = np.ones((result.shape[0], result.shape[1]), dtype=result.dtype) * 255
                image = np.dstack((result, alpha_channel))

                b, g, r, a = cv2.split(image)
                black_mask = (b == 0) & (g == 0) & (r == 0)
                a[black_mask] = 0
                result_image = cv2.merge([b, g, r, a])
            else:
                result_image = result

            output_path = os.path.join(self.output_folder, f"hsv_{i:04d}.png")
            cv2.imwrite(output_path, result_image)

        self.info_label.setText(f"批量处理完成，结果已保存到 {self.output_folder}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VideoFrameExtractorApp()
    window.show()
    sys.exit(app.exec_())