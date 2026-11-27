import os
import sys
import argparse

# Force UTF-8 for console output on Windows
os.environ["PYTHONIOENCODING"] = "utf-8"

from src.ner_tagger import AddressNER
from src.normalizer import AddressNormalizer
from src.pipeline import AddressParsingPipeline
from src.evaluator import evaluate_pipeline

def main():
    parser = argparse.ArgumentParser(description="AI-based Indian Address Parser & Standardizer Pipeline")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Train command
    train_parser = subparsers.add_parser("train", help="Train the NER and Normalizer models")
    
    # Evaluate command
    eval_parser = subparsers.add_parser("evaluate", help="Evaluate the pipeline against the rule-based baseline")
    
    # Parse command
    parse_parser = subparsers.add_parser("parse", help="Parse a single messy address")
    parse_parser.add_argument("address", type=str, help="Raw messy address text to parse")
    
    args = parser.parse_args()
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(base_dir, "models")
    data_dir = os.path.join(base_dir, "data")
    geo_data_path = os.path.join(data_dir, "geo_data.json")
    train_csv = os.path.join(data_dir, "train_data.csv")
    test_csv = os.path.join(data_dir, "test_data.csv")
    
    if args.command == "train":
        print("=== Training Pipeline Models ===")
        # 1. Train NER model
        print("\n--- Training NER Model ---")
        ner = AddressNER()
        ner.train(train_csv)
        ner.save(os.path.join(models_dir, "ner_model.pkl"))
        
        # 2. Train Normalizer model
        print("\n--- Training Normalizer Model ---")
        norm = AddressNormalizer()
        norm.train(train_csv)
        norm.save(os.path.join(models_dir, "normalizer.pkl"))
        print("\nAll models trained and saved successfully!")
        
    elif args.command == "evaluate":
        print("=== Evaluating Pipeline vs Rule-Based Baseline ===")
        pipeline = AddressParsingPipeline(models_dir, geo_data_path)
        report_df = evaluate_pipeline(pipeline, test_csv)
        
        print("\nEvaluation Report:")
        print("=" * 80)
        # Use pandas formatting to display nicely in CLI
        print(report_df.to_string(index=False))
        print("=" * 80)
        
    elif args.command == "parse":
        pipeline = AddressParsingPipeline(models_dir, geo_data_path)
        print("\n=== Processing Address ===")
        print(f"Input: {args.address}")
        
        res = pipeline.process(args.address)
        
        print("\n1. STANDARDIZED COMPONENTS:")
        print("-" * 30)
        for k, v in res["standardized_address"].items():
            print(f"  {k:10}: {v}")
            
        print("\n2. FORMATTED POSTAL ADDRESS:")
        print("-" * 30)
        print(res["formatted_address"])
        
        print("\n3. PIPELINE DETAILS:")
        print("-" * 30)
        print(f"  Language Detected    : {res['pipeline_steps']['language']}")
        print(f"  Overall Confidence   : {res['overall_confidence']:.2%}")
        print(f"  PIN-State Consistent : {res['pin_consistency']['valid']} ({res['pin_consistency']['message']})")
        print(f"  Geocoding Found      : {res['geocoding']['found']}")
        if res['geocoding']['found']:
            print(f"  Geocoding Source     : {res['geocoding']['source']}")
            print(f"  Coordinates (Lat/Lon): {res['geocoding']['latitude']:.5f}, {res['geocoding']['longitude']:.5f}")
        print("-" * 30)
        
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
