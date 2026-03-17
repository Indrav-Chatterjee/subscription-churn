Subscription Churn Early Warning & Retention Strategy  
Project Overview

This project analyzes user behavior in a subscription-based digital product to understand why customers churn and how to reduce churn through targeted retention strategies.

The objective is to:

* Identify drivers of churn

* Build a machine learning model to predict churn

* Design a data-driven retention strategy

* Estimate the business impact of retention interventions

The project includes data cleaning, analytics, churn prediction modeling, and dashboard visualization.

Business Objective-Reduce subscription churn by identifying at-risk users early and deploying targeted retention strategies.

North Star Metric-Monthly Retention Rate

Supporting KPIs-

1. Churn Rate

2. Retention Rate

3. Renewal Success Rate

4. Payment Failure Rate

5. Average Active Days per Week

6. Average Usage Minutes per Week

7. Revenue Retained / Lost

8. Campaign Response Rate

9. Average Sessions per Week

10. Engagement Band Distribution

Churn Definition-A user is considered churned if the subscription is cancelled  
OR not renewed within 14 days of expiry.

Prediction Horizon-Predict churn 14 days ahead

Observation Window-Last 4 weeks of user behaviour

StakeHolder Questions-  
Q1.What is the current churn rate of the platform?  
Ans: (From the dataset)-Total users \-2500,churned users-679  
Churn rate=27.2%  
Approximately 27% of users churned, meaning over one quarter of subscribers either cancelled or allowed their subscription to expire. This indicates a significant retention problem and highlights the need for proactive churn prevention strategies.

Q2.Which subscription plans experience the highest churn?  
Ans:Basic-31.9%  
      Standard-25.2%  
      Premium-18.2%  
The Basic plan has the highest churn rate (\~32%), while the Premium plan has the lowest (\~18%). This suggests that lower-priced plans may attract less committed users or may provide insufficient perceived value.

Q3.Does user engagement affect churn?  
Ans: Low Engagement Level-86%  
        Medium Engagement level-50%  
        High Engagement Level-17%  
Engagement is the strongest predictor of churn.  
Low-engagement users churn at over 86%, while highly engaged users churn only \~17%. This indicates that declining usage is a key early warning signal.

Q4.Which geographic segments have higher churn?  
Ans:Using city-tier segmentation  
Tier 1- 23.8% churn rate  
Tier 2-28.7% churn rate  
Tier 3-27.8% churn rate  
Users from Tier 2 and Tier 3 cities churn more frequently than Tier 1 users. This may indicate differences in affordability, payment reliability, or product engagement across regions.

Q5.Are marketing campaigns generating user engagement?  
Ans:Using campaign touchpoint dataset  
Metrics:  
Click rate-12.2%  
Offer redemption rate-0.17%  
Campaign messages generate moderate engagement (≈12% click rate), but actual offer redemption is extremely low (\~0.17%), indicating that current retention offers may not be compelling enough.

Q6.Do payment issues correlate with churn risk?  
Ans:No failure-33% churn rate  
Failure \-27% churn rate  
Payment failure exists but does not appear to be a primary churn driver.

Q7.Can early behavioral signals predict churn?  
Ans:From the analysis, strong early predictors include low engagement,declining usage,basic plan subscribers and users from tier 2/3 cities.  
Thus we can conclude behavioral indicators provide early warning signals.

# 

# 

# 

# 

# How to Run the Project

### 1\. Run ETL pipeline

This will generate the curated datasets in the /data folder.

### 2\. Run analysis notebook

Open:

analysis.ipynb

Run all cells to reproduce:

* KPI analysis

* cohort analysis

* churn model

* impact estimation

The ETL pipeline performs the following tasks:

1. Load raw datasets

2. Remove duplicates

3. Standardize text fields

4. Convert date formats

5. Handle missing values

6. Create derived features

Feature engineering includes:

tenure\_days

engagement\_band

usage\_trend

payment\_failure signals

renewal\_due\_flag

The ETL script automatically generates the curated datasets.

Dashboard-

A dashboard was built to visualize key insights.

Dashboard sections:

Executive Summary

Cohorts & Segments

Driver Diagnostics

Model & Targeting

The dashboard highlights:

* churn trends

* cohort retention

* churn drivers

* high-risk users for targeting

