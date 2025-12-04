# Trained ML models stored here

## Models

- `visa_classifier.pkl` - Main classification model
- `feature_scaler.pkl` - Feature scaling/normalization

## Training

Models are trained using historical visa decision data.

Initial system uses rule-based scoring until sufficient training data is collected.

## Retraining

Models should be retrained:
- Monthly with new data
- When accuracy drops
- After policy changes
- When adding new visa types

## Backup

Keep versioned backups:
```
models/
├── visa_classifier.pkl          # Current
├── feature_scaler.pkl           # Current
└── backups/
    ├── visa_classifier_v1.pkl
    ├── visa_classifier_v2.pkl
    └── feature_scaler_v2.pkl
```
