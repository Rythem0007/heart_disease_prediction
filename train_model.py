#!/usr/bin/env python
# coding: utf-8

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import joblib
import os
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

# === Load dataset (use relative path instead of hardcoded C:\ path) ===
df = pd.read_csv("heart.csv")   # keep heart.csv in the same folder as this script
df.head()

pd.set_option("display.float", "{:.2f}".format)
df.describe()

df.target.value_counts().plot(kind="bar", color=["salmon", "lightblue"])

# Checking for missing values
df.isna().sum()

categorical_val = []
continous_val = []
for column in df.columns:
    print('==============================')
    print(f"{column} : {df[column].unique()}")
    if len(df[column].unique()) <= 10:
        categorical_val.append(column)
    else:
        continous_val.append(column)

plt.figure(figsize=(15, 15))
for i, column in enumerate(categorical_val, 1):
    plt.subplot(3, 3, i)
    df[df["target"] == 0][column].hist(bins=35, color='blue', label='No Heart Disease', alpha=0.6)
    df[df["target"] == 1][column].hist(bins=35, color='red', label='Heart Disease', alpha=0.6)
    plt.legend()
    plt.xlabel(column)

plt.figure(figsize=(15, 15))
for i, column in enumerate(continous_val, 1):
    plt.subplot(3, 2, i)
    df[df["target"] == 0][column].hist(bins=35, color='blue', label='No Heart Disease', alpha=0.6)
    df[df["target"] == 1][column].hist(bins=35, color='red', label='Heart Disease', alpha=0.6)
    plt.legend()
    plt.xlabel(column)

plt.figure(figsize=(10, 8))
plt.scatter(df.age[df.target==1], df.thalach[df.target==1], c="salmon")
plt.scatter(df.age[df.target==0], df.thalach[df.target==0], c="lightblue")
plt.title("Heart Disease in function of Age and Max Heart Rate")
plt.xlabel("Age")
plt.ylabel("Max Heart Rate")
plt.legend(["Disease", "No Disease"])

# Correlation matrix
corr_matrix = df.corr()
fig, ax = plt.subplots(figsize=(15, 15))
ax = sns.heatmap(corr_matrix, annot=True, linewidths=0.5, fmt=".2f", cmap="YlGnBu")
bottom, top = ax.get_ylim()
ax.set_ylim(bottom + 0.5, top - 0.5)

df.drop('target', axis=1).corrwith(df.target).plot(kind='bar', grid=True, figsize=(12, 8), 
                                                   title="Correlation with target")

categorical_val.remove('target')
dataset = pd.get_dummies(df, columns=categorical_val)

def print_score(clf, X_train, y_train, X_test, y_test, train=True):
    if train:
        pred = clf.predict(X_train)
        clf_report = pd.DataFrame(classification_report(y_train, pred, output_dict=True))
        print("Train Result:\n================================================")
        print(f"Accuracy Score: {accuracy_score(y_train, pred) * 100:.2f}%")
        print(clf_report)
        print(confusion_matrix(y_train, pred))
    else:
        pred = clf.predict(X_test)
        clf_report = pd.DataFrame(classification_report(y_test, pred, output_dict=True))
        print("Test Result:\n================================================")        
        print(f"Accuracy Score: {accuracy_score(y_test, pred) * 100:.2f}%")
        print(clf_report)
        print(confusion_matrix(y_test, pred))

X = dataset.drop('target', axis=1)
y = dataset.target

# Save feature names
feature_names = X.columns.tolist()
joblib.dump(feature_names, "feature_names.pkl")

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

s_sc = StandardScaler()
col_to_scale = ['age', 'trestbps', 'chol', 'thalach', 'oldpeak']
X_train[col_to_scale] = s_sc.fit_transform(X_train[col_to_scale])
X_test[col_to_scale] = s_sc.transform(X_test[col_to_scale])

# Save scaler
joblib.dump(s_sc, "scaler.pkl")

# Train Logistic Regression
lr_clf = LogisticRegression(solver='liblinear')
lr_clf.fit(X_train, y_train)

# Save model
joblib.dump(lr_clf, "model.pkl")

# Print results
print_score(lr_clf, X_train, y_train, X_test, y_test, train=True)
print_score(lr_clf, X_train, y_train, X_test, y_test, train=False)

test_score = accuracy_score(y_test, lr_clf.predict(X_test)) * 100
train_score = accuracy_score(y_train, lr_clf.predict(X_train)) * 100

results_df = pd.DataFrame(data=[["Logistic Regression", train_score, test_score]], 
                          columns=['Model', 'Training Accuracy %', 'Testing Accuracy %'])
results_df
