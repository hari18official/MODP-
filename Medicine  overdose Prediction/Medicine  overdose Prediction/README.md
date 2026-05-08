# MedicSafe v6.0 — Clinical Overdose Prediction Engine

MedicSafe is a high-precision, enterprise-grade clinical decision support system designed to predict the risk of medicine overdose based on patient vitals and clinical context. Utilizing an advanced XGBoost machine learning model, MedicSafe provides real-time risk assessment and detailed clinical reports for medical professionals.

---

## 🚀 Key Features

- **Multi-Step Assessment**: Intuitive UI flow covering Demographics, Clinical Vitals, and Medication Protocol.
- **High-Precision Prediction**: Powered by an XGBoost Classifier trained on 15,000+ synthetic patient records.
- **Dynamic Clinical Reports**: Generates professional PDF-style report cards with color-coded risk levels.
- **Side Effect Integration**: Automatically displays known adverse reactions for prescribed medications.
- **Vitals Analysis**: Detailed breakdown of patient age, weight, heart rate, blood pressure, and body temperature.

## 🛠️ Technology Stack

- **Frontend**: Streamlit (Premium Custom CSS Interface)
- **Machine Learning**: XGBoost, Scikit-learn
- **Data Processing**: Pandas, NumPy
- **Serialization**: Pickle

---

## 📥 Installation

Follow these steps to set up the project on your local machine:

1. **Install Python**: Ensure you have Python 3.9+ installed. You can download it from [python.org](https://www.python.org/).
2. **Explore the Directory**: Navigate to the directory containing the project files.
3. **Install Dependencies**: Open a terminal/command prompt and run:
   ```bash
   pip install -r requirements.txt
   ```

## 🏁 How to Run

To launch the MedicSafe application, run the following command in your terminal:

```bash
streamlit run app.py
```

After running the command, the application will automatically open in your default web browser.

---

## 📂 Project Structure

- `app.py`: The main entry point for the Streamlit web application.
- `train_model.py`: The pipeline used for training and evaluating the XGBoost model.
- `generate_data.py`: Script used to create the synthetic clinical dataset.
- `model.pkl`: The trained XGBoost model artifact.
- `requirements.txt`: List of necessary Python libraries.
- `*.pkl`: Various LabelEncoders for categorical data processing (Gender, Medicine, Problem).
- `synthetic_data.csv`: The dataset used for training and testing.

---

## 👨‍💻 Author
**Project Day Presentation**
*Developed for Medicine Overdose Prediction Analysis*

---

> **Disclaimer**: This tool is for demonstration and presentation purposes only. It uses synthetic data and is not intended for clinical use without official certification and valid medical datasets.
