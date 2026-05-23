# Presentation Script — F1-Strategy-Sim
**Graduation Project Defense 2026 — Nguyễn Sơn Hà**

---

## Slide 1 — Title

Good morning/afternoon, everyone. My name is Nguyễn Sơn Hà, student ID 2022601244, under the supervision of Msc. Nguyễn Thị Hương Lan.

Today I will present my graduation project titled **"Development of a Web-Based System for Lap Time Prediction and Strategy Simulation in Formula 1 Using Telemetry Data"**.

This project combines real-world motorsport data, machine learning, and modern web development to build an open-source tool for F1 race strategy analysis.

---

## Slide 2 — Agenda Overview

Here is the outline of today's presentation.

I will start by explaining what telemetry data is and how it relates to the specific problem I am solving. Then I will walk through the research objectives, system architecture, and how the data pipeline works. After that, I will present the core machine learning model and the strategy classifier and pit optimizer. Finally, I will share the results and conclusions.

---

## Slide 3 — F1 Strategy Problem: Specific Analysis Flow

Let me now present the specific problem this system solves — and how it is structured end to end.

**What is the input data?** The system consumes two types of data: race telemetry — including speed, throttle, brake pressure, gear position, DRS status, tire compound and tire age — as well as historical lap times and driver standings.

**What type of data collection is used?** Data is collected automatically using the FastF1 Python library, which fetches official F1 session data from 2018 to 2025. Historical standings are pulled from the Jolpica API covering 2000 to 2025. All data is stored in a structured PostgreSQL database.

**How is the data preprocessed?** Raw data goes through cleaning to remove noise and outliers, followed by feature engineering — we calculate tire age per stint, lap time deltas, and estimated fuel loads — then normalize all features using StandardScaler.

**What results are obtained through ML?** Three models produce results: XGBoost predicts lap times, GradientBoosting classifies the optimal strategy as one-stop, two-stop, or three-stop, and a SciPy optimizer calculates the exact pit lap windows.

**What purpose do these results serve?** The system gives teams, researchers, and racing enthusiasts the ability to explore optimal pit stop windows and compare strategy scenarios — without needing proprietary team software.

**How are results evaluated?** For lap time prediction: MAE of 0.32 seconds, RMSE of 0.51 seconds, and R² of 0.94. For strategy classification: 81% accuracy and an F1 Score of 0.78.

---

## Slide 4 — Research Objectives

The system is built around three core objectives.

First, **ML-Based Lap Time Prediction** — using machine learning to predict lap times based on real race conditions such as tire compound, fuel load, and track temperature.

Second, **Strategy Classification** — the system classifies the optimal race strategy for a given scenario: one-stop, two-stop, or three-stop, helping teams choose the best approach for each race.

Third, **Optimal Pit Stop Calculation** — using mathematical optimization to find the exact pit laps that minimize total race time.

Together, these three capabilities form a complete, open-source race strategy analysis tool.

---

## Slide 5 — System Architecture Components

This slide shows the overall system architecture.

The system follows a layered architecture: data is fetched from external sources and stored in PostgreSQL, a FastAPI backend exposes RESTful endpoints and runs the ML inference, and a React frontend visualizes predictions, strategy comparisons, and telemetry charts.

The architecture is designed to be modular — each layer can be updated independently, for example to plug in a new ML model or add a new data source.

---

## Slide 6 — Telemetry Data & Data Pipeline

Before going into the models, I want to clearly explain what telemetry data is.

**Telemetry data** is real-time sensor data transmitted wirelessly from the F1 car to the pit wall during racing. A modern F1 car has over 300 sensors measuring parameters simultaneously — including speed up to 370 km/h, throttle percentage, brake pressure, gear position, DRS activation status, tire temperature, and RPM.

We access this data through the **FastF1 Python library**, which provides official F1 telemetry for sessions from 2018 to 2025. It downloads car data, lap timing, weather, and track conditions per session.

The data is sampled at approximately **10 Hz** — meaning 10 readings per second per channel — producing around 50,000 data points per driver per race session. This high-frequency data is what makes precise lap time modeling possible.

---

## Slide 7 — Database Design

The database is built on PostgreSQL and is organized into 11 structured tables covering sessions, drivers, constructors, laps, pit stops, telemetry, and simulation results.

To support fast querying, we defined 14 indexes on frequently joined and filtered columns. Three analytical views are pre-built for common queries such as driver standings and tire performance by compound.

A dedicated simulations table stores full snapshots of each strategy run, allowing users to revisit and compare past simulations. Unique constraints ensure data integrity, and the schema is designed to scale as more seasons are added.

---

## Slide 8 — Core ML Model: XGBoost Lap Time Predictor

Now I will explain the core machine learning model in detail.

**Input features:** For each lap, we feed in the tire compound — Soft, Medium, or Hard — tire age in laps, estimated fuel load, track temperature, a driver reference pace factor, and sector time deltas. All features are normalized using StandardScaler before being passed to the model.

**Model:** We use **XGBoost Regressor** — a gradient boosted decision tree ensemble. The model is configured with 500 estimators, a maximum depth of 6, and a learning rate of 0.05. XGBoost is particularly effective here because it captures the non-linear relationship between tire degradation and lap time — something linear models cannot do well.

**Output and validation:** The model outputs a predicted lap time in seconds, for example: 1 minute 21.47 seconds plus or minus 0.32 seconds for Soft tires at lap age 8. We used an 80/20 train-test split with 5-fold cross-validation on the training set to prevent data leakage and ensure the results generalize to unseen races.

The final performance: MAE of 0.32 seconds, RMSE of 0.51 seconds, and R² of 0.94 — all exceeding our predefined targets.

---

## Slide 9 — Evaluation Metrics Explained

To properly evaluate the model, I used three standard regression metrics. Let me explain what each one means.

**MAE — Mean Absolute Error — equals 0.32 seconds.** This is the average absolute difference between predicted and actual lap times. Our value of 0.32 seconds means the model is off by less than a third of a second on average, which is highly precise in the context of F1 timing where race outcomes can be decided by tenths of a second.

**RMSE — Root Mean Squared Error — equals 0.51 seconds.** Unlike MAE, RMSE penalizes larger errors more heavily. The fact that our RMSE is only slightly above our MAE confirms that the model handles outlier laps — such as safety car periods or unusual tire behavior — effectively without large spikes in error.

**R² — Coefficient of Determination — equals 0.94.** This measures how much of the variance in lap times the model explains. An R² of 1.0 would mean a perfect model. Our score of 0.94 means the model explains 94% of the variation in lap times — which indicates an excellent fit and strong predictive power.

---

## Slide 10 — Strategy Classifier & Pit Optimizer

Beyond lap time prediction, the system includes two more models.

The **Strategy Classifier** uses a GradientBoostingClassifier to categorize the optimal race strategy as one-stop, two-stop, or three-stop. It achieved 81% accuracy during testing with an F1 Score of 0.78 across all three strategy classes, confirming it performs reliably even on less common three-stop strategies.

The **Pit Optimizer** uses SciPy's minimize function with a quadratic tire degradation model to find the exact pit lap windows that minimize total race time. Rather than classifying a strategy type, it calculates the mathematically optimal lap to pit given the current race state.

Together, these two models complement the lap time predictor to provide a complete race strategy recommendation pipeline.

---

## Slide 11 — Backend API Functionality

The backend is built with FastAPI and exposes five RESTful endpoints covering lap time prediction, strategy simulation, telemetry retrieval, driver rankings, and AI-powered recommendations.

Access is secured with JWT authentication. Business logic is isolated in service classes — one per domain — making the code easy to maintain and extend. Pydantic schemas enforce strict input validation at every endpoint boundary, ensuring only well-formed requests reach the ML models.

---

## Slide 12 — Results Summary

To summarize the results across all three models:

The **Lap Time Predictor** achieved an R² of 0.94 with a MAE of 0.32 seconds — surpassing all predefined performance targets.

The **Strategy Classifier** achieved 81% accuracy across three strategy classes with an F1 Score of 0.78, validating its effectiveness in real-world classification scenarios.

The **Pit Optimizer** successfully minimizes total race time using the quadratic tire degradation model, providing actionable pit window recommendations.

Data coverage spans from 2000 to 2025 for driver and constructor standings, and from 2018 to 2025 for high-frequency telemetry — giving the models a comprehensive and diverse training foundation.

---

## Slide 13 — Conclusion & Future Work

In conclusion, the **F1-Strategy-Sim** project successfully delivers a complete, open-source web-based system for lap time prediction and race strategy simulation using real F1 telemetry data.

The system integrates a full data pipeline, three machine learning models, a RESTful API, and an interactive React frontend — and all performance targets have been met or exceeded.

For future work, I plan to explore live race timing feeds for real-time strategy updates, automated model retraining as new seasons are published, and a mobile companion application. On the ML side, I plan to investigate LSTM-based sequence models to better capture the temporal patterns in tire degradation over a full race stint.

---

## Slide 14 — Thank You

That concludes my presentation. Thank you for your time and attention.

I am happy to answer any questions about the system architecture, the machine learning models, or any other aspect of the project.

---

*Estimated total speaking time: approximately 12–15 minutes*
