"""Train disease prediction model."""

from ai.disease_predictor import DiseasePredictor


def main():
    print("======================================")
    print("Training disease prediction model...")
    print("======================================")

    predictor = DiseasePredictor()

    print("\nTraining complete!")
    print("Model saved successfully.")
    print(f"Classes: {list(predictor.model.classes_)}")


if __name__ == "__main__":
    main()