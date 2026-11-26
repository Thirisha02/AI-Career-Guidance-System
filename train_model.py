import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import pickle

data = {
    'CGPA': [8.5, 7.0, 9.0, 6.0, 8.0, 5.5, 9.2, 7.5, 6.5, 8.8,
             7.8, 5.0, 9.5, 6.8, 8.2, 7.2, 5.8, 9.1, 8.6, 6.2],
    'Aptitude': [85, 60, 90, 45, 80, 40, 95, 70, 50, 88,
                 75, 35, 98, 55, 82, 65, 42, 92, 87, 48],
    'Communication': [80, 65, 90, 50, 75, 45, 95, 70, 55, 85,
                      78, 40, 98, 60, 82, 68, 48, 93, 88, 52],
    'Placed': [1, 0, 1, 0, 1, 0, 1, 1, 0, 1,
               1, 0, 1, 0, 1, 0, 0, 1, 1, 0]
}

df = pd.DataFrame(data)

X = df[['CGPA', 'Aptitude', 'Communication']]
y = df['Placed']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)

with open('placement_model.pkl', 'wb') as file:
    pickle.dump(model, file)

print("Model trained successfully!")
print("Accuracy:", accuracy)
print("Model saved successfully!")