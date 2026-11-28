# Methodology and Experiment Protocol

## Reproducibility record
For each experiment, record the dataset version, included/excluded records, lead selection, sampling frequency, annotation mapping, beat-window definition, preprocessing parameters, split identifiers, random seed, model configuration, software versions, and evaluation metrics. Do not include private patient identifiers in logs.

## Leakage prevention
1. Assign complete records (and subjects, where identifiers are available) to train, validation, or test partitions.
2. Never randomly distribute individual beats from the same recording across partitions.
3. Fit scalers, imputers, feature selectors, and learned transforms on training data only.
4. Apply fitted transforms unchanged to validation, test, and inference data.
5. Keep the test set untouched during hyperparameter selection.
6. Use grouped cross-validation by record where feasible.

## Beat segmentation
Use reference beat annotations to define a fixed window around each eligible beat. Document pre- and post-annotation sample counts and handling of record boundaries. If a 187-sample representation is used, specify how the original waveform is resampled or interpolated to that length. Keep the original sampling rate distinct from the model input representation.

## Preprocessing tracks

### Waveform track
- Convert signal values to a consistent numeric representation.
- Handle missing, invalid, and boundary segments explicitly.
- Evaluate filtering only after documenting its frequency response and effect on morphology.
- Normalize each beat with a numerical epsilon or defined constant-signal policy.
- Shape model input as (number_of_beats, samples_per_beat, 1).

### Engineered-feature track
Candidate statistical features include mean, standard deviation, minimum, maximum, peak-to-peak amplitude, skewness, kurtosis, energy, and zero-crossing rate. Peak and rhythm features must use context from the continuous ECG record. RR intervals are differences between successive detected or annotated R-peak locations expressed in seconds. Do not infer HRV from a single isolated beat. Store feature names and ordering with the scaler and model artifact.

## Model baselines

### Random Forest
Start with a reproducible baseline and modest hyperparameter search. Candidate dimensions: n_estimators (100, 200), max_depth (10, 20, None), min_samples_split (2, 5), and class_weight (balanced). Use grouped cross-validation by record and optimize a predeclared class-sensitive metric such as macro F1.

### 1D-CNN
A candidate architecture may use Conv1D blocks with increasing filter counts (for example 32, 64, 128), batch normalization, nonlinear activation, pooling, dropout, and a softmax output. Validate architecture and input shape experimentally. Use early stopping and learning-rate reduction based on validation performance. Calculate class weights from training labels only.

## Evaluation protocol
Report:
- Number of records and beats per split
- Per-class support
- Per-class precision, recall, and F1
- Macro and weighted F1
- Raw and normalized confusion matrices
- One-vs-rest ROC-AUC where valid, with averaging method stated
- Training duration and inference-latency measurement method
- Error analysis for minority classes and confusing class pairs

Do not fabricate results. Compare models on the same held-out records and label definitions. Include uncertainty or repeated-split variability where feasible.

## API contract principles
Validate finite numeric values, expected sample count, supported model identifiers, and model artifact availability. Responses should include predicted class, class scores, model/version metadata, and a non-clinical-use disclaimer. Reject malformed requests clearly. Do not output a clinical urgency tier based only on a predicted beat class.

## Responsible-use boundary
NALAORA-ECG is an academic prototype. It is not a medical device, has not been clinically validated, and must not be used for diagnosis, patient triage, emergency routing, or treatment decisions. Any future clinical research requires appropriate institutional, ethical, privacy, regulatory, and clinical oversight.
