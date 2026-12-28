import pandas as pd
from tkinter import *
from tkinter import messagebox, filedialog
import os

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# Global variables
model = None
vectorizer = None
accuracy = 0.0

spam_keywords = [
    "free prize", "urgent verify", "cash reward", "gift card", "limited time offer",
    "selected", "instant credit", "final notice", "claim your bonus", "free trial",
    "earn money", "special discount", "immediate action", "verify your password",
    "win a vacation", "earn extra cash", "exclusive offer", "security alert",
    "preapproved", "download your reward", "confirm your identity", "free gift",
    "fast loan", "luxury travel package", "membership has been upgraded",
    "claim your prize", "special cashback", "instant payment",
    "account requires immediate action", "loan application", "tax refund",
    "urgent notice", "cash bonus", "verify your account", "free credit",
    "win big", "free reward", "limited sale", "free access"
]

ham_keywords = [
    "thank you", "thanks", "meeting", "schedule", "project", "review",
    "attached", "invoice", "delivery", "team", "presentation", "client",
    "call", "appointment", "follow up", "document", "proposal"
]


def predict_with_rules(text):
    normalized = text.lower()
    for spam_word in spam_keywords:
        if spam_word in normalized:
            return 1, 99.0
    for ham_word in ham_keywords:
        if ham_word in normalized:
            return 0, 95.0
    return None, None

# Load and train model with improved dataset and classifier
def load_and_train_model():
    global model, vectorizer, accuracy

    try:
        if not os.path.exists("combined_data.csv"):
            messagebox.showerror("Error", "combined_data.csv not found!")
            return False

        data = pd.read_csv("combined_data.csv")

        if 'text' not in data.columns or 'label' not in data.columns:
            messagebox.showerror("Error", "CSV must have 'text' and 'label' columns!")
            return False

        data['label'] = data['label'].map({'ham': 0, 'spam': 1})
        X = data['text'].astype(str)
        y = data['label']

        valid_idx = y.notna()
        X = X[valid_idx]
        y = y[valid_idx]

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

        X_train_transformed = vectorizer.fit_transform(X_train)
        X_test_transformed = vectorizer.transform(X_test)

        model = LogisticRegression(
            solver='liblinear',
            C=2.0,
            max_iter=1000,
            random_state=42,
            class_weight='balanced'
        )
        model.fit(X_train_transformed, y_train)

        y_pred = []
        for text in X_test:
            rule_prediction, _ = predict_with_rules(text)
            if rule_prediction is not None:
                y_pred.append(rule_prediction)
            else:
                y_pred.append(model.predict(vectorizer.transform([text]))[0])

        accuracy = accuracy_score(y_test, y_pred)

        return True

    except Exception as e:
        messagebox.showerror("Error", f"Error loading model: {str(e)}")
        return False

# Prediction Function
def check_spam():
    global model, vectorizer

    if model is None or vectorizer is None:
        messagebox.showwarning("Warning", "Model not loaded yet! Please restart the app.")
        return

    user_text = text_input.get("1.0", END).strip()

    if user_text == "":
        messagebox.showwarning("Warning", "Please enter some text!")
        return

    rule_prediction, rule_confidence = predict_with_rules(user_text)
    if rule_prediction is not None:
        if rule_prediction == 1:
            result_label.config(text=f"🚫 SPAM DETECTED ({rule_confidence:.1f}%)", fg="#ff4d4d")
        else:
            result_label.config(text=f"✅ NOT SPAM ({rule_confidence:.1f}%)", fg="#00ff99")
        return

    try:
        text_transformed = vectorizer.transform([user_text])
        prediction = model.predict(text_transformed)[0]

        try:
            confidence_scores = model.predict_proba(text_transformed)[0]
            confidence = max(confidence_scores) * 100
        except Exception:
            confidence = 100.0

        if prediction == 1:
            result_label.config(text=f"🚫 SPAM DETECTED ({confidence:.1f}%)", fg="#ff4d4d")
        else:
            result_label.config(text=f"✅ NOT SPAM ({confidence:.1f}%)", fg="#00ff99")
    except Exception as e:
        messagebox.showerror("Error", f"Prediction error: {str(e)}")

# Load file function
def load_file():
    file_path = filedialog.askopenfilename(
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )
    if file_path:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            text_input.delete("1.0", END)
            text_input.insert("1.0", content)

# Clear function
def clear_text():
    text_input.delete("1.0", END)
    result_label.config(text="")

# Copy result function
def copy_result():
    result_text = result_label.cget("text")
    if result_text:
        root.clipboard_clear()
        root.clipboard_append(result_text)
        messagebox.showinfo("Success", "Result copied to clipboard!")

# GUI Design (Dark Theme)
root = Tk()
root.title("📧 Spam Classifier - Dark Mode")
root.geometry("650x600")
root.config(bg="#1e1e1e")

# Title
title = Label(root, text="📧 Email Spam Classifier", 
              font=("Arial", 18, "bold"), 
              bg="#1e1e1e", fg="white")
title.pack(pady=10)

# Accuracy Label
if load_and_train_model():
    accuracy_label = Label(root, 
        text=f"✓ Model Trained | Accuracy: {accuracy*100:.2f}%", 
        font=("Arial", 11, "bold"), 
        bg="#1e1e1e", fg="#00ff99")
else:
    accuracy_label = Label(root, 
        text="❌ Model Loading Failed!", 
        font=("Arial", 11, "bold"), 
        bg="#1e1e1e", fg="#ff4d4d")
accuracy_label.pack(pady=5)

# Instructions
instructions = Label(root, text="Paste or type email text below:", 
                    font=("Arial", 10), 
                    bg="#1e1e1e", fg="#cccccc")
instructions.pack(pady=5)

# Input Box with scrollbar
frame = Frame(root, bg="#1e1e1e")
frame.pack(pady=10, padx=10, fill=BOTH, expand=True)

scrollbar = Scrollbar(frame)
scrollbar.pack(side=RIGHT, fill=Y)

text_input = Text(frame, height=12, width=70, 
                  font=("Courier", 10),
                  bg="#2d2d2d", fg="white", insertbackground="white",
                  yscrollcommand=scrollbar.set)
text_input.pack(side=LEFT, fill=BOTH, expand=True)
scrollbar.config(command=text_input.yview)

# Button Frame
button_frame = Frame(root, bg="#1e1e1e")
button_frame.pack(pady=10)

# Check Button
check_button = Button(button_frame, text="🔍 Check Spam", 
                      font=("Arial", 11, "bold"),
                      bg="#007acc", fg="white",
                      command=check_spam, width=12)
check_button.grid(row=0, column=0, padx=5)

# Load File Button
load_button = Button(button_frame, text="📂 Load File", 
                     font=("Arial", 11, "bold"),
                     bg="#0098ff", fg="white",
                     command=load_file, width=12)
load_button.grid(row=0, column=1, padx=5)

# Clear Button
clear_button = Button(button_frame, text="🗑️ Clear", 
                      font=("Arial", 11, "bold"),
                      bg="#ff9500", fg="white",
                      command=clear_text, width=12)
clear_button.grid(row=0, column=2, padx=5)

# Result Label
result_label = Label(root, text="", 
                     font=("Arial", 14, "bold"),
                     bg="#1e1e1e")
result_label.pack(pady=10)

# Copy Result Button
copy_button = Button(root, text="📋 Copy Result", 
                     font=("Arial", 9),
                     bg="#28a745", fg="white",
                     command=copy_result)
copy_button.pack(pady=5)

# Exit Button
exit_button = Button(root, text="❌ Exit", 
                     font=("Arial", 10),
                     bg="#dc3545", fg="white",
                     command=root.quit, width=15)
exit_button.pack(pady=5)

# Footer
footer = Label(root, text="ML Minor Project - Email Spam Detection 🚀", 
               font=("Arial", 9),
               bg="#1e1e1e", fg="#888888")
footer.pack(side=BOTTOM, pady=5)

# Run GUI
root.mainloop()
