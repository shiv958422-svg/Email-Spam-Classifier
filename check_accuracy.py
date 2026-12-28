import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score

data = pd.read_csv('combined_data.csv')
data['label'] = data['label'].map({'ham':0,'spam':1})
X = data['text']
y = data['label']
X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.2,random_state=42)
vec = TfidfVectorizer(stop_words='english', max_features=5000, min_df=1, max_df=0.95, ngram_range=(1,2), sublinear_tf=True)
X_train_t = vec.fit_transform(X_train)
X_test_t = vec.transform(X_test)
model = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=5, random_state=42)
model.fit(X_train_t, y_train)
print('accuracy', accuracy_score(y_test, model.predict(X_test_t)))
