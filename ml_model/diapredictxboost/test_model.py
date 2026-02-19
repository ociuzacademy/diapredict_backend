import pickle
import pandas as pd
import numpy as np

def load_artifacts():
    print("Loading model and encoders...")
    try:
        with open('diabetes_model.pkl', 'rb') as f:
            model = pickle.load(f)
        with open('gender_encoder.pkl', 'rb') as f:
            le_gender = pickle.load(f)
        with open('smoking_encoder.pkl', 'rb') as f:
            le_smoking = pickle.load(f)
        return model, le_gender, le_smoking
    except FileNotFoundError as e:
        print(f"Error loading artifacts: {e}")
        return None, None, None

def get_user_input(le_gender, le_smoking):
    print("\n--- Diabetes Prediction Input ---")
    
    # Gender
    print(f"Gender options: {le_gender.classes_}")
    while True:
        gender = input("Enter Gender: ").strip()
        gender_input_map = {c.lower(): c for c in le_gender.classes_}
        if gender.lower() in gender_input_map:
            gender = gender_input_map[gender.lower()]
            break
        print("Invalid gender. Please try again.")
    gender_enc = le_gender.transform([gender])[0]

    # Age
    while True:
        try:
            age = float(input("Enter Age: "))
            if age < 0 or age > 120:
                 confirm = input(f"Warning: Age {age} seems unusual. Are you sure? (y/n): ").lower()
                 if confirm != 'y': continue
            break
        except ValueError:
            print("Invalid input. Please enter a number.")

    # Hypertension
    while True:
        try:
            hypertension = int(input("Hypertension (0 for No, 1 for Yes): "))
            if hypertension in [0, 1]:
                break
            print("Please enter 0 or 1.")
        except ValueError:
            print("Invalid input.")

    # Heart Disease
    while True:
        try:
            heart_disease = int(input("Heart Disease (0 for No, 1 for Yes): "))
            if heart_disease in [0, 1]:
                break
            print("Please enter 0 or 1.")
        except ValueError:
            print("Invalid input.")

    # Smoking History
    print(f"Smoking History options: {le_smoking.classes_}")
    while True:
        smoking = input("Enter Smoking History: ").strip()
        smoking_input_map = {c.lower(): c for c in le_smoking.classes_}
        if smoking.lower() in smoking_input_map:
            smoking = smoking_input_map[smoking.lower()]
            smoking_enc = le_smoking.transform([smoking])[0]
            break
        print("Invalid option. Please try again.")

    # BMI
    while True:
        know_bmi = input("Do you know the BMI? (yes/no): ").strip().lower()
        if know_bmi in ['yes', 'y']:
            while True:
                try:
                    bmi = float(input("Enter BMI: "))
                    if bmi > 100:
                         confirm = input(f"Warning: BMI {bmi} is very high. Are you sure? (y/n): ").lower()
                         if confirm != 'y': continue
                    break
                except ValueError:
                    print("Invalid input. Please enter a number.")
            break
        elif know_bmi in ['no', 'n']:
            print("Let's calculate BMI.")
            while True:
                try:
                    weight = float(input("Enter Weight (kg): "))
                    height_cm = float(input("Enter Height (cm): "))
                    height_m = height_cm / 100
                    bmi = weight / (height_m ** 2)
                    print(f"Calculated BMI: {bmi:.2f}")
                    break
                except ValueError:
                    print("Invalid input.")
            break
        else:
            print("Please answer yes or no.")

    # HbA1c Level
    while True:
        try:
            hba1c = float(input("Enter HbA1c Level: "))
            if hba1c > 20:
                confirm = input(f"Warning: HbA1c Level {hba1c} is extremely high. Are you sure? (y/n): ").lower()
                if confirm != 'y': continue
            break
        except ValueError:
            print("Invalid input. Please enter a number.")

    # Blood Glucose Level
    while True:
        try:
            glucose = float(input("Enter Blood Glucose Level: "))
            if glucose < 50 or glucose > 500:
                 confirm = input(f"Warning: Blood Glucose Level {glucose} seems extreme. Are you sure? (y/n): ").lower()
                 if confirm != 'y': continue
            break
        except ValueError:
            print("Invalid input. Please enter a number.")

    data = {
        'gender': [gender_enc],
        'age': [age],
        'hypertension': [hypertension],
        'heart_disease': [heart_disease],
        'smoking_history': [smoking_enc],
        'bmi': [bmi],
        'HbA1c_level': [hba1c],
        'blood_glucose_level': [glucose]
    }
    
    return pd.DataFrame(data)

def main():
    print("=== Diabetes Prediction Tool ===")
    model, le_gender, le_smoking = load_artifacts()
    if not model:
        return

    while True:
        df_input = get_user_input(le_gender, le_smoking)
        
        print("\nPredicting...")
        prediction = model.predict(df_input)[0]
        probability = model.predict_proba(df_input)[0][1]
        
        result = "Diabetic" if prediction == 1 else "Not Diabetic"
        print(f"\n>>> Prediction: {result}")
        print(f">>> Probability of Diabetes: {probability:.2%}")
        
        again = input("\nTest again? (y/n): ").strip().lower()
        if again != 'y':
            break

if __name__ == "__main__":
    main()
