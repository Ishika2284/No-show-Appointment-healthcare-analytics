🏥 Healthcare No-Show Prediction System
A full-stack web application that predicts whether a patient will attend or miss a medical appointment using Machine Learning.

🚀 What This Project Does
This project helps hospitals or clinics:

Predict if a patient will show up or not

Give a reason for the prediction

Show analytics dashboard

Store prediction history

Generate PDF reports

🧠 How It Works (Simple Explanation)
User enters:

Age

SMS reminder (0 = No, 1 = Yes)

Days (gap between booking & appointment)

Backend:

Uses a trained ML model (Logistic Regression)

Predicts:

✅ Attend

❌ No-show

System also gives:

Reason (based on data patterns)

Stores data in database

Frontend:

Shows dashboard

Displays charts & history

🏗️ Project Structure
project/
│
├── backend/
│ ├── app.py # Main Flask server
│ ├── train_model.py # ML training script
│ ├── model.pkl # Trained model
│ ├── scaler.pkl # Data scaler
│ ├── database.db # SQLite database
│ └── requirements.txt # Python dependencies
│
├── frontend/
│ ├── public/
│ │ └── index.html # Root HTML
│ └── src/
│ ├── App.js # React UI
│ └── index.js
⚙️ Technologies Used
🔹 Backend
Python

Flask

SQLite

JWT Authentication

Scikit-learn (ML)

🔹 Frontend
React.js

Chart.js

Framer Motion (animations)

📊 Machine Learning Model
Algorithm: Logistic Regression

Features used:

Age

SMS received

Days difference

Preprocessing:

Scaling using StandardScaler

🔐 Authentication
Uses JWT (JSON Web Token)

Secure login system

Token required for:

Prediction

Dashboard

Reports

🧾 Features
✅ Login system
✅ Predict appointment outcome
✅ Reason for prediction
✅ Dashboard (cards + charts)
✅ Prediction history table
✅ PDF report download
✅ Animated UI

▶️ How to Run the Project
🔹 Step 1: Backend Setup
cd backend
pip install -r requirements.txt
python train_model.py
python app.py
👉 Backend runs on:
http://127.0.0.1:5000

🔹 Step 2: Frontend Setup
cd frontend
npm install
npm start
👉 Frontend runs on:
http://localhost:3000
