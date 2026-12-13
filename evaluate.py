"""Run the test set and save a report to results.md. Run: python evaluate.py"""
import json

from rag import MODEL, REFUSAL, TOP_K, answer

tests = json.load(open("test_questions.json", encoding="utf-8"))
rows, passed = [], 0
for t in tests:
    text, _ = answer(t["question"])
    low = text.lower()
    refused = REFUSAL.lower() in low
    if t.get("should_refuse"):
        ok = refused
    else:  # each group needs at least one of its words, plus a citation
        ok = (not refused and ".pdf" in low
              and all(any(w in low for w in group) for group in t["must_contain"]))
    passed += ok
    status = "PASS" if ok else "FAIL"
    print(status, "-", t["question"])
    rows.append(f"## {status}: {t['question']}\n\n{text}\n")

score = f"{passed}/{len(tests)} ({100 * passed / len(tests):.0f}%)"
print("\nScore:", score)
with open("results.md", "w", encoding="utf-8") as f:
    f.write(f"# Evaluation\n\nModel: {MODEL}, top_k: {TOP_K}, score: {score}\n\n" + "\n".join(rows))
