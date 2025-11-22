import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os

print("Starting model training...")

# Load data
df = pd.read_csv('Bank Customer Churn Prediction.csv')
print(f"Loaded {len(df)} rows from CSV")

# Feature columns (excluding customer_id and churn)
feature_columns = [
    'credit_score', 'country', 'gender', 'age', 'tenure', 
    'balance', 'products_number', 'credit_card', 
    'active_member', 'estimated_salary'
]

X = df[feature_columns].copy()
y = df['churn']

print(f"Features: {feature_columns}")
print(f"Target distribution: {y.value_counts().to_dict()}")

# Encode categorical variables
label_encoders = {}

for col in ['country', 'gender']:
    le = LabelEncoder()
    X[col] = le.fit_transform(X[col])
    label_encoders[col] = le
    print(f"Encoded {col}: {list(le.classes_)}")

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"Training set: {len(X_train)} samples")
print(f"Test set: {len(X_test)} samples")

# Train model
print("Training Random Forest model...")
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)
model.fit(X_train, y_train)

# Evaluate
train_score = model.score(X_train, y_train)
test_score = model.score(X_test, y_test)
print(f"Training Accuracy: {train_score:.4f}")
print(f"Test Accuracy: {test_score:.4f}")

# Feature importance
feature_importance = pd.DataFrame({
    'feature': feature_columns,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)
print("\nTop 5 Important Features:")
print(feature_importance.head())

# Create outputs directory
os.makedirs('model_files', exist_ok=True)

# Save model and metadata
joblib.dump(model, 'model_files/churn_model.pkl')
joblib.dump(label_encoders, 'model_files/label_encoders.pkl')
joblib.dump(feature_columns, 'model_files/feature_columns.pkl')

print("\n✅ Model training complete!")
print("📁 Files saved in 'model_files/' directory:")
print("   - churn_model.pkl")
print("   - label_encoders.pkl")
print("   - feature_columns.pkl")
