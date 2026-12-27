from src.toxicity_detector import LABELS, THRESHOLD, ToxicityDetector


def main() -> int:
    """Create one detector, then read messages until the user exits."""
    print("GameGuard AI | English gaming chat toxicity detector", flush=True)
    try:
        detector = ToxicityDetector()
    except RuntimeError as error:
        print(error)
        return 1

    print(f"Type exit to quit. The overall toxicity threshold is provisional ({THRESHOLD}).")
    while True:
        try:
            message = input("Gaming chat> ")
        except (EOFError, KeyboardInterrupt):
            break
        if message.strip().lower() == "exit":
            break
        try:
            result = detector.compare(message)
        except ValueError as error:
            print(error)
            continue
        print(f"Original:     {result['original']}")
        print(f"Preprocessed: {result['normalized']}")
        print("Operations:", ", ".join(result["operations"]) or "none")
        print(f"{'Category':<18}{'Original':>12}{'Preprocessed':>15}")
        for key, label in LABELS.items():
            print(f"{label:<18}{result['original_scores'][key]:>12.2%}"
                  f"{result['normalized_scores'][key]:>15.2%}")
        print(f"{'Overall':<18}{result['original_classification']:>12}"
              f"{result['normalized_classification']:>15}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
