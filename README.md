# 🕵️‍♂️ Anomaly Detected: E-Learning "Ghost Student" Analysis

### 🎓 Academic Context
This project is the **Final Semester Exam (UAS)** for the **Algorithm and Programming** course, completed during the **1st Semester**. The analysis focuses on identifying irregular learning behaviors on e-learning platforms using **Anomaly Detection** methods.

### ⚠️ Disclaimer & Acknowledgment
- **Research Status:** This project was developed for academic purposes as part of my first-semester curriculum. While the code logic has been tested, limitations in handling specific data cases may still exist.
- **Discussion:** This project is open for academic discussions regarding the data analysis methods and logic used.

### 🛠️ Methodology & Logic
The project processes data from JSON format into a DataFrame structure to calculate student behavior metrics:
1. **Data Flattening:** Transforming nested data into individual activity rows.
2. **Behavioral Labeling:** Categorizing students as **POTENSIAL_HANTU** (Potential Ghost) based on strict quantitative criteria:
   - Total Activities $\ge 30$
   - Total Video Duration $\ge 600$ minutes
   - Number of Quizzes $\le 1$
   - Activity Variety $\le 2$ unique types
3. **Session Analysis:** Grouping activities into "learning sessions" based on a 30-minute time interval threshold.
4. **Sequence Scoring:** Analyzing student compliance with the ideal learning sequence (Video → Material → Quiz → Forum).

### 📁 Files in Repository
- `main_analysis.py`: The primary Python script containing the processing and analysis logic.
- `data_aktivitas_50_mahasiswa_time.json`: The student activity dataset used as input.

### 📊 Analysis Results
This project successfully identifies students with anomalous activity patterns. Further analysis includes comparing metrics between "Normal" and "Potential Ghost" students to evaluate their learning session effectiveness.
