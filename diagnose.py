import os
import sys

print("Current Directory:", os.getcwd())
print("Files in current directory:")
for f in os.listdir('.'):
    print(f"  - {f}")

print("\nChecking combined_data.csv:")
if os.path.exists('combined_data.csv'):
    size = os.path.getsize('combined_data.csv')
    print(f"  ✓ File exists! Size: {size} bytes")
    
    # Try to read CSV
    try:
        import pandas as pd
        df = pd.read_csv('combined_data.csv')
        print(f"  ✓ CSV loaded! Shape: {df.shape}")
        print(f"  Columns: {list(df.columns)}")
    except Exception as e:
        print(f"  ✗ Error reading CSV: {e}")
else:
    print("  ✗ combined_data.csv NOT FOUND!")
    print("  Creating it now...")
    
    # Create sample data
    data = """text,label
Meet me at the coffee shop tomorrow,ham
Click here to claim your free prize now,spam
How are you doing today,ham
Congratulations You won cash,spam
Can you send me the report,ham"""
    
    with open('combined_data.csv', 'w') as f:
        f.write(data)
    print("  ✓ Created combined_data.csv")
