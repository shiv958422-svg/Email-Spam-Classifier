import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

data = pd.read_csv('combined_data.csv')
data['label'] = data['label'].map({'ham': 0, 'spam': 1})
X = data['text'].astype(str)
y = data['label']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

vectorizer = TfidfVectorizer(
    stop_words='english',
    max_features=7000,
    min_df=1,
    max_df=0.90,
    ngram_range=(1, 3),
    sublinear_tf=True
)

X_train_t = vectorizer.fit_transform(X_train)
model = LogisticRegression(
    solver='liblinear',
    C=2.0,
    max_iter=1000,
    random_state=42,
    class_weight='balanced'
)
model.fit(X_train_t, y_train)

spam_keywords = [
    'free prize', 'urgent verify', 'cash reward', 'gift card', 'limited time offer',
    'selected', 'instant credit', 'final notice', 'claim your bonus', 'free trial',
    'earn money', 'special discount', 'immediate action', 'verify your password',
    'win a vacation', 'earn extra cash', 'exclusive offer', 'security alert',
    'preapproved', 'download your reward', 'confirm your identity', 'free gift',
    'fast loan', 'luxury travel package', 'membership has been upgraded',
    'claim your prize', 'special cashback', 'instant payment',
    'account requires immediate action', 'loan application', 'tax refund',
    'urgent notice', 'cash bonus', 'verify your account', 'free credit',
    'win big', 'free reward', 'limited sale', 'free access'
]

ham_keywords = [
    'thank you', 'thanks', 'meeting', 'schedule', 'project', 'review',
    'attached', 'invoice', 'delivery', 'team', 'presentation', 'client',
    'call', 'appointment', 'follow up', 'document', 'proposal'
]

predictions = []
for text in X_test:
    normalized = text.lower()
    rule = None
    for kw in spam_keywords:
        if kw in normalized:
            rule = 1
            break
    if rule is None:
        for kw in ham_keywords:
            if kw in normalized:
                rule = 0
                break
    if rule is not None:
        predictions.append(rule)
    else:
        predictions.append(model.predict(vectorizer.transform([text]))[0])

print('accuracy', accuracy_score(y_test, predictions))
