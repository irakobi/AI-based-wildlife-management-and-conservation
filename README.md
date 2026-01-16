# AI-based Wildlife Management and Conservation

This repository contains research code, documentation, and experiments for an **AI-based wildlife trajectory analysis system**, with a primary focus on **classifying animal species from GPS movement data**.

The current stage of the project investigates **binary species classification** (Elephant vs Non-Elephant) using daily GPS trajectories, with strong emphasis on **cross-study generalization** and **scientific reproducibility**.

---

## Research Motivation

Wildlife monitoring increasingly relies on GPS telemetry data. Automating species identification and movement pattern understanding can support:
- Conservation planning
- Human–wildlife conflict mitigation
- Habitat usage analysis
- Ecological research at scale

**Core Research Question (R1):**  
Can wildlife species (or species groups) be identified from GPS trajectory traces alone, and what movement features contribute most to discrimination across space and time?

---

## Dataset

Data are sourced from the **Movebank Data Repository**, spanning multiple species, studies, and geographic regions across Africa.

**Important:**  
Raw data are **not included** in this repository due to licensing and size constraints.  
Instead, the notebook references data stored externally (e.g., Google Drive).
But you can find the data used "[here.](https://drive.google.com/drive/folders/1ZUqXntfPmSaElauNvFtWl55x1WRo1bPV?usp=sharing)"

Species used include:
- Elephant
- Wildebeest
- Lion
- Caracal
- Buffalo
- Baboon
- Cheetah  
(and others where available)

---

## Method Overview

### 1. Trajectory Resampling
- Raw GPS tracks are resampled to **1-hour resolution**
- Duplicate timestamps are aggregated
- Missing hours are explicitly represented

### 2. Daily Sequence Construction
- Each training sample represents **one animal-day**
- Fixed sequence length: **24 hours**
- Days with insufficient coverage are filtered
- Padding + masks are used for variable-length days

### 3. Feature Engineering (Movement-Only)
- GPS coordinates are projected onto the unit sphere
- Movement steps are computed as:
  - Δx, Δy, Δz
- Diurnal movement patterns encoded using:
  - sin(hour), cos(hour)

Final timestep feature vector:

### 4. Models Evaluated
- LSTM (baseline)
- 1D CNN
- Temporal Convolutional Network (TCN)
- Transformer (best-performing baseline)

### 5. Evaluation Strategy
- **Study-held-out test split** (no geographic leakage)
- Metrics:
  - Accuracy
  - Balanced Accuracy
  - F1-score
  - ROC-AUC
- Per-species diagnostic analysis for error interpretation

---

## Key Findings (So Far)

- Transformers outperform LSTM, CNN, and TCN baselines on movement-only data
- Daily GPS trajectories partially separate species, but ambiguity remains
- Wildebeest and Lion show strong movement overlap with Elephants
- Species-weighted sampling alters decision behavior but does not fully resolve ambiguity
- Errors reflect **ecological similarity**, not only model limitations

Full experimental results and confusion matrices are documented in `docs/project_report.docx`.

---

## Repository Contents

- `notebooks/`
  - `wildlife_trajectory_classification.ipynb`  
    End-to-end pipeline: data prep → modeling → evaluation
- `docs/`
  - Research documentation, formulas, and figures
- `assets/`
  - Example outputs and visualizations

---

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

## License

This project is licensed under the **Creative Commons Attribution-NonCommercial 4.0 (CC BY-NC 4.0)** license.