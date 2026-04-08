import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# LOAD DATASET (IMPORTANT: file must be in same folder)
df = pd.read_csv("KaggleV2-May-2016.csv")

# CLEAN DATA
df['No-show'] = df['No-show'].map({'No': 0, 'Yes': 1})

df['ScheduledDay'] = pd.to_datetime(df['ScheduledDay'])
df['AppointmentDay'] = pd.to_datetime(df['AppointmentDay'])

# FEATURE ENGINEERING
df['days'] = abs((df['AppointmentDay'] - df['ScheduledDay']).dt.days)

X = df[['Age', 'SMS_received', 'days']]
y = df['No-show']

# HANDLE NULLS
X = X.fillna(0)

# SCALE
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# SPLIT
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2)

# MODEL
model = LogisticRegression(max_iter=200)
model.fit(X_train, y_train)

# PREDICT
y_pred = model.predict(X_test)

# METRICS
acc = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

# SAVE MODEL
pickle.dump(model, open("model.pkl", "wb"))
pickle.dump(scaler, open("scaler.pkl", "wb"))

# SAVE METRICS
with open("metrics.txt", "w") as f:
    f.write(f"{round(acc*100,2)},{round(precision*100,2)},{round(recall*100,2)},{round(f1*100,2)}")

# CONFUSION MATRIX
cm = confusion_matrix(y_test, y_pred)
plt.figure(figsize=(4,3))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues")
plt.savefig("static/confusion.png")

# FEATURE IMPORTANCE
importance = model.coef_[0]
features = ['Age','SMS','Days']

plt.figure()
plt.bar(features, importance)
plt.savefig("static/feature.png")

print("✅ Model trained using Kaggle dataset")