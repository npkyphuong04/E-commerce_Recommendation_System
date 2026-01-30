"""
Script để chạy so sánh giữa Content-based và Collaborative Filtering
"""

import pandas as pd
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from recommendation_engine import run_recommendation_comparison

def main():
    print("🚀 Starting Recommendation System Comparison...")
    print("Loading data...")

    try:
        # Load the clean data
        products_df = pd.read_csv("models/clean_data.csv")
        print(f"✅ Loaded {len(products_df)} products")
        print(f"📊 Data columns: {products_df.columns.tolist()}")

        # Run the comparison
        results = run_recommendation_comparison(products_df)

        if results:
            print("\n✅ Comparison completed successfully!")

            # Save results to file
            import json
            with open('comparison_results.json', 'w', encoding='utf-8') as f:
                # Convert numpy types to native Python types for JSON serialization
                json_results = {}
                for key, value in results.items():
                    if key != 'models':  # Skip models as they can't be serialized
                        if isinstance(value, dict):
                            json_results[key] = {k: float(v) if isinstance(v, (int, float)) else v for k, v in value.items()}
                        else:
                            json_results[key] = value

                json.dump(json_results, f, indent=2, ensure_ascii=False)

            print("📁 Results saved to comparison_results.json")

        else:
            print("❌ Comparison failed!")

    except FileNotFoundError:
        print("❌ Error: Could not find models/clean_data.csv")
        print("Make sure you're running this from the project root directory")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
