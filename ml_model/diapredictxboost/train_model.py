import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pickle

def train_diabetes_model():
    print("Loading dataset...")
    try:
        df = pd.read_csv('diabetes_prediction_dataset.csv')
    except FileNotFoundError:
        print("Error: diabetes_prediction_dataset.csv not found.")
        return

    print("Preprocessing data...")
    # Encode Gender
    le_gender = LabelEncoder()
    df['gender'] = le_gender.fit_transform(df['gender'])
    
    # Encode Smoking History
    # Using LabelEncoder for tree-based XGBoost is generally efficient enough
    le_smoking = LabelEncoder()
    df['smoking_history'] = le_smoking.fit_transform(df['smoking_history'])

    # Features and Target
    X = df.drop('diabetes', axis=1)
    y = df['diabetes']

    print(f"Dataset shape: {df.shape}")
    print("Splitting data into training and testing sets...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Training XGBoost model...")
    model = xgb.XGBClassifier(
        objective='binary:logistic',
        eval_metric='logloss',
        random_state=42
    )
    model.fit(X_train, y_train)

    print("Evaluating model...")
    y_pred = model.predict(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    print(f"Accuracy: {acc:.4f}")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    print("\nSaving model and encoders...")
    with open('diabetes_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    # Also save model in XGBoost native format for portable loading
    try:
        model.save_model('diabetes_model.json')
        print("Model also saved to 'diabetes_model.json' (XGBoost native format)")
    except Exception as e:
        print(f"Warning: failed to save native XGBoost model: {e}")
    
    with open('gender_encoder.pkl', 'wb') as f:
        pickle.dump(le_gender, f)

    with open('smoking_encoder.pkl', 'wb') as f:
        pickle.dump(le_smoking, f)
        
    print("Model saved to 'diabetes_model.pkl'")
    print("Encoders saved to 'gender_encoder.pkl' and 'smoking_encoder.pkl'")

if __name__ == "__main__":
    train_diabetes_model()
