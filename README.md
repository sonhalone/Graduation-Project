# Graduation-Project
# 🏎️ F1-Strategy-Sim: Lap Time Prediction & Strategy Simulation

**Development of a Web-Based System for Lap Time Prediction and Strategy Simulation in Formula One Using Telemetry Data**

F1-Strategy-Sim is a full-stack web application designed to analyze Formula One telemetry data, predict lap times, and simulate race strategies. By leveraging historical and real-time data from the FastF1 library, this platform provides deep insights into driver performance, tire degradation, and optimal race tactics.

---

## 🎯 Core Objectives

This project is built around four primary pillars:

1. **Lap Time Prediction:** Utilizes machine learning models to forecast lap times based on various parameters such as tire age, tire compound, fuel load, track temperature, and historical driver pace.
2. **Strategy Prediction:** Simulates race strategies by analyzing tire degradation curves and pit-stop time loss to predict the most effective pit windows (e.g., one-stop vs. two-stop, undercut potential).
3. **Ranking System:** Evaluates and ranks drivers and constructors based on performance metrics, consistency, race pace, and predicted outcomes across different circuits.
4. **Recommendation Engine:** Provides actionable, real-time recommendations for race engineers or fans, suggesting optimal tire compounds and pit-stop laps to maximize race position.

---

## 🛠️ Technology Stack

This project utilizes a modern, robust tech stack to handle everything from heavy data processing to interactive front-end visualizations.

### Backend & Database
* **Backend Framework:** Python with FastAPI (or Flask) for building high-performance, asynchronous REST APIs.
* **Database:** PostgreSQL for storing historical race data, session metadata, and saved user simulations.

### Machine Learning & Data Processing
* **Data Source:** [FastF1](https://github.com/theOehrly/Fast-F1) library to fetch telemetry, timing, and session data directly from F1.
* **Data Processing:** Pandas and NumPy for rigorous data cleaning, transformation, and feature engineering.
* **Machine Learning:** Scikit-learn and XGBoost for training high-accuracy regression models (lap times) and classification models (strategy choices).

### Frontend & Visualization
* **Frontend Framework:** ReactJS for building a responsive, interactive, and dynamic user interface.
* **Visualization:** Plotly and Matplotlib for rendering interactive telemetry graphs (e.g., speed vs. distance, throttle/brake traces, and tire degradation curves).

---

## 🚀 Getting Started

Follow these instructions to set up the project locally for development and testing.

### Prerequisites
* Python 3.9+
* Node.js (v16+)
* PostgreSQL installed and running
