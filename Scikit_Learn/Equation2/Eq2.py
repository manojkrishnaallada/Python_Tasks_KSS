# Import Libraries
from random import randint
from sklearn.linear_model import LinearRegression
 
# CREATE TRAINING DATA - 100 Examples
TRAIN_SET_LIMIT = 1000
TRAIN_SET_COUNT = 100
 
TRAIN_INPUT = list()
TRAIN_OUTPUT = list()
 
for i in range(TRAIN_SET_COUNT):
    a = randint(0, TRAIN_SET_LIMIT)
    b = randint(0, TRAIN_SET_LIMIT)
    c = randint(0, TRAIN_SET_LIMIT)
    d = randint(0, TRAIN_SET_LIMIT)
    op = (7 * a) + (3 * b) + (4 * c) + (9 * d)
    TRAIN_INPUT.append([a, b, c, d])
    TRAIN_OUTPUT.append(op)
 
# CREATE TESTING DATA - 1 New Example
# a=10, b=20, c=30, d=40
# Real Answer = 70 + 60 + 120 + 360 = 610
X_TEST = [[10, 20, 30, 40]]
 
# TRAIN THE MODEL
predictor = LinearRegression(n_jobs=-1)
predictor.fit(X=TRAIN_INPUT, y=TRAIN_OUTPUT)
 
# TEST THE MODEL
outcome = predictor.predict(X=X_TEST)
coefficients = predictor.coef_
 
print(f"Outcome: {outcome}")
print(f"Coefficients: {coefficients}")

