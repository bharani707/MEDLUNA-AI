# NALAORA-ECG — Academic Project Synopsis

## Project title
**NALAORA-ECG: Deep Learning and Signal Feature Engineering for ECG Arrhythmia Classification**

## Abstract
Electrocardiography (ECG) records the electrical activity of the heart. Reviewing large volumes of ECG data can be time-consuming and requires specialist expertise. NALAORA-ECG is an educational machine-learning prototype that investigates heartbeat classification using signal processing, engineered features, and deep learning.

The proposed system compares two approaches: a Random Forest classifier trained on statistical and morphology-related features, and a one-dimensional Convolutional Neural Network (1D-CNN) trained on fixed-length heartbeat waveforms. Evaluation will use record-aware data partitions and class-sensitive metrics such as per-class precision and recall, macro F1-score, and confusion-matrix analysis. A FastAPI service is planned to expose experimental model predictions through a validated interface.

The initial benchmark is the MIT-BIH Arrhythmia Database. Annotation symbols will be mapped to the five AAMI heartbeat categories (N, S, V, F, Q) using a documented convention. This is an academic prototype, not a clinically validated diagnostic or triage device.

## Problem statement
ECG interpretation requires careful analysis of waveform morphology and rhythm. Manual review can be demanding. Machine-learning systems can also be biased by class imbalance or produce misleadingly optimistic results when beats from the same recording appear in both training and test sets. This project aims to build a reproducible pipeline that compares two modeling approaches, prevents record-level data leakage, and communicates its limitations.

## Objectives
1. Develop reproducible ECG data loading, annotation mapping, segmentation, and preprocessing.
2. Extract statistical and beat-morphology features for a classical ML baseline.
3. Train a regularized 1D-CNN on fixed-length ECG beat waveforms.
4. Address class imbalance using training-only strategies such as class weighting.
5. Compare models using macro F1, per-class precision/recall, confusion matrices, and suitable multiclass ROC-AUC analysis.
6. Build a FastAPI interface for experimental inference with schema validation and clear disclaimers.
7. Document limitations and reproducibility steps.

## Proposed methodology

### Dataset and annotation mapping
Use the MIT-BIH Arrhythmia Database from PhysioNet. Record the dataset version, selected records, lead selection, sampling frequency, annotation symbols, and exact mapping to AAMI classes. Document excluded symbols and beats. The five categories are Normal (N), Supraventricular ectopic (S), Ventricular ectopic (V), Fusion (F), and Unknown/other (Q), according to the adopted mapping convention.

### Preprocessing and segmentation
Split complete records into training, validation, and test partitions before fitting data-dependent transformations. Define a beat-centred window around reference annotations. If waveforms are represented using 187 samples, document the original sampling frequency, window duration, and resampling/interpolation method.

Normalize each beat with safeguards for near-zero variance. Fit scalers only on training data. Savitzky–Golay filtering may be evaluated as a smoothing operation, but it is not a complete solution for baseline wander or every ECG noise source.

### Feature engineering
Candidate features include mean, standard deviation, minimum, maximum, peak-to-peak amplitude, skewness, kurtosis, signal energy, and zero-crossing rate. R-peak and RR-interval features require context from the continuous ECG record. A single isolated beat segment is insufficient to estimate meaningful beat-to-beat HRV.

### Model development
**Random Forest:** Train a Scikit-learn Random Forest on engineered features. Tune a modest hyperparameter grid using cross-validation that respects record grouping. Use class weighting where appropriate.

**1D-CNN:** Train a TensorFlow/Keras Conv1D model on fixed-length beat waveforms. Batch normalization, dropout, early stopping, and learning-rate scheduling may be used. Calculate class weights from training labels only.

### Evaluation
Evaluate on a held-out record-level test set. Report macro F1, per-class precision and recall, confusion matrices, and one-vs-rest ROC-AUC only when test data support reliable calculation. Include class support counts. Do not select a model based on test-set performance or report fabricated results.

### API and user interface
A FastAPI service is planned to validate input shape and values, load model and preprocessing artifacts, and return class scores and technical metadata. Outputs must be described as model predictions, not diagnoses. No automatic clinical urgency routing will be implemented.

## Expected outcome
A reproducible academic prototype containing data preparation code, two model pipelines, evaluation reports, an inference API, and project documentation. Experimental results will be added only after training and evaluation are completed.

## Scope and limitations
- The benchmark does not represent every patient population, device, lead configuration, or acquisition condition.
- Beat-level benchmark performance does not establish patient-level diagnostic performance.
- Class imbalance, annotation conventions, and record selection can materially affect results.
- The system is not approved or validated for diagnosis, triage, emergency decisions, or treatment.
- Real patient data require appropriate authorization, consent, governance, and privacy safeguards.

## Keywords
ECG, arrhythmia classification, MIT-BIH, signal processing, feature engineering, Random Forest, 1D-CNN, class imbalance, FastAPI, machine learning.
