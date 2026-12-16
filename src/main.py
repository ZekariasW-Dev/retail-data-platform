import subprocess
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = [
    "extract_categories.py",
    "extract_products.py",
    "extract_customers.py",
    "extract_addresses.py",
    "extract_orders.py",
    "extract_order_items.py",
    "extract_payments.py",
]
def main():
    print("Starting Online Retail Data Pipeline")
    for script in SCRIPTS:
        script_path = PROJECT_ROOT / "src" / script
        print(f"\nRunning: {script}")
        subprocess.run(
            [sys.executable, str(script_path)],
            cwd=PROJECT_ROOT,
            check=True
        )
        print(f"Completed: {script}")
    print("\nAll extraction scripts completed successfully.")
if __name__ == "__main__":
    main()
