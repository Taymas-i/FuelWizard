# ⛽ FuelWizard - Real-World Fuel Cost Calculator


**FuelWizard** is a data-driven web application that calculates accurate fuel costs for Volkswagen and Opel cars based on real factory data. Unlike simple calculators, FuelWizard accounts for the car's age and mileage (odometer) to estimate engine wear and tear.

🔗 **Live Demo:** [Click here to try FuelWizard](https://fuelwizard-fyjjnr6us5yp2g6wqxeffz.streamlit.app/)

---

## 🚀 Key Features

* **Real Factory Data:** Powered by a database of over 20,000+ car configurations scraped from technical specs.
* **Wear & Tear Logic:** Features a smart algorithm that estimates efficiency loss based on the car's mileage (e.g., a car with 200k km consumes more than a new one).
* **Driving Modes:** Calculate costs specifically for **City**, **Highway**, or **Mixed** driving conditions.
* **Smart Filling:** Missing factory data (like specific city consumption) is mathematically imputed using domain-specific ratios derived from the dataset.

---

## 🛠️ Engineering Pipeline

This project is not just a UI; it is a full-stack data engineering project consisting of three stages:

### 1. Data Scraping (The Mining) 🕷️
Custom Python scripts were built using **BeautifulSoup** and **Requests** to scrape nested data structures (Brand -> Model -> Generation -> Engine).
* *Target:* Auto-Data.net
* *Scale:* Extracted technical specs for Volkswagen and Opel models (Tank size, HP, Fuel Consumption, Year).

### 2. Data Cleaning & Engineering 🧹
Raw data is messy. A Jupyter Notebook pipeline was used to:
* Standardize fuel types (e.g., merging "Petrol", "Gasoline" into one category).
* Handle missing values (`NaN`) using group-based imputation (e.g., filling a missing Golf tank size with the average tank size of other Golf models).
* Calculate median ratios to estimate missing City/Highway consumption figures.

### 3. Application ( The Product) 💻
The frontend is built with **Streamlit** for a fast and interactive user experience. It filters the cleaned CSV database in real-time based on user selection.

---

