# ML Model Directory

This folder contains the pre-trained diabetes prediction model files.

## Expected Files

Upload the following files to this directory:
- `diabetes_model.pkl` - The trained model file (pickle format)
- `scaler.pkl` - The feature scaler (if applicable)

## Supported Model Formats

- `.pkl` - Pickle files (scikit-learn)
- `.joblib` - Joblib files
- `.h5` - Keras/TensorFlow models
- `.pt` or `.pth` - PyTorch models

## Usage

Once you upload your model files, update the `predictor.py` file to load and use your model.
