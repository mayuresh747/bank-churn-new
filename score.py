import json
import pandas as pd
import joblib
import os

def init():
    """
    This function is called when the container starts.
    Load your model and any other artifacts here.
    """
    global model
    global label_encoders
    global feature_columns
    
    # Azure ML sets this environment variable to the model directory
    model_path = os.getenv('AZUREML_MODEL_DIR')
    
    print(f"[INIT] Starting initialization...")
    print(f"[INIT] Model path: {model_path}")
    
    try:
        # Load the trained model
        model_file = os.path.join(model_path, 'churn_model.pkl')
        model = joblib.load(model_file)
        print(f"[INIT] ✅ Model loaded from {model_file}")
        
        # Load label encoders for categorical variables
        encoders_file = os.path.join(model_path, 'label_encoders.pkl')
        label_encoders = joblib.load(encoders_file)
        print(f"[INIT] ✅ Label encoders loaded: {list(label_encoders.keys())}")
        
        # Load feature column names
        features_file = os.path.join(model_path, 'feature_columns.pkl')
        feature_columns = joblib.load(features_file)
        print(f"[INIT] ✅ Feature columns loaded: {feature_columns}")
        
        print("[INIT] ✅ Initialization complete!")
        
    except Exception as e:
        print(f"[INIT] ❌ Error during initialization: {str(e)}")
        import traceback
        traceback.print_exc()
        raise

def run(raw_data):
    """
    This function is called for each prediction request.
    Process the input data and return predictions.
    """
    try:
        print(f"[RUN] Received request")
        
        # Parse the JSON input
        data = json.loads(raw_data)
        print(f"[RUN] Parsed JSON successfully")
        
        # Extract input_data section
        input_data = data.get('input_data', {})
        columns = input_data.get('columns', [])
        data_values = input_data.get('data', [])
        
        print(f"[RUN] Columns ({len(columns)}): {columns}")
        print(f"[RUN] Number of rows: {len(data_values)}")
        
        if not data_values:
            raise ValueError("No data provided in 'input_data.data'")
        
        # Create DataFrame from input
        df = pd.DataFrame(data_values, columns=columns)
        print(f"[RUN] Created DataFrame with shape: {df.shape}")
        
        # Encode categorical variables using the saved encoders
        for col in ['country', 'gender']:
            if col in df.columns:
                print(f"[RUN] Encoding column: {col}")
                
                # Get the encoder for this column
                le = label_encoders[col]
                
                # Handle values that weren't seen during training
                def safe_encode(value):
                    if value in le.classes_:
                        return le.transform([value])[0]
                    else:
                        # Use the first class as default for unknown values
                        print(f"[RUN] Warning: Unknown value '{value}' for {col}, using default")
                        return le.transform([le.classes_[0]])[0]
                
                df[col] = df[col].apply(safe_encode)
                print(f"[RUN] ✅ Encoded {col}")
        
        # Ensure columns are in the exact order expected by the model
        df = df[feature_columns]
        print(f"[RUN] Reordered columns to match training")
        
        # Make predictions
        print(f"[RUN] Making predictions...")
        predictions = model.predict_proba(df)
        
        # Extract probability of churn (class 1)
        churn_probabilities = predictions[:, 1].tolist()
        
        print(f"[RUN] ✅ Predictions: {churn_probabilities}")
        
        # Return result as JSON
        result = {
            "predictions": churn_probabilities,
            "model_version": "1.0.0",
            "num_predictions": len(churn_probabilities)
        }
        
        return json.dumps(result)
        
    except Exception as e:
        error_msg = f"[RUN] ❌ Error: {str(e)}"
        print(error_msg)
        import traceback
        traceback.print_exc()
        
        # Return error as JSON
        return json.dumps({
            "error": str(e),
            "error_type": type(e).__name__
        })
