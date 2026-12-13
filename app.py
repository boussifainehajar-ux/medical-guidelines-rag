"""Web interface. Run: python app.py"""
import gradio as gr

from rag import answer, collection

DISCLAIMER = "⚠️ For information only. This is not medical advice."
MAX_CHARS = 500  # limits API cost per question


def ask(question):
    question = question.strip()
    if not question:
        return "Please type a question.", ""
    if len(question) > MAX_CHARS:
        return f"Please keep questions under {MAX_CHARS} characters.", ""
    try:
        text, sources = answer(question)
    except Exception as error:
        print(error)
        return "Something went wrong. Check the terminal for details.", ""
    return f"{text}\n\n{DISCLAIMER}", "\n".join(f"• {s}" for s in sources)


demo = gr.Interface(
    fn=ask,
    inputs=gr.Textbox(label="Your question"),
    outputs=[gr.Textbox(label="Answer"), gr.Textbox(label="Passages retrieved from")],
    examples=[["At what blood pressure should drug treatment start?"],
              ["Which drug classes are first-line for hypertension?"]],
    cache_examples=False,
    title="Medical Guidelines Assistant (RAG)",
    description="Answers come only from the indexed public guidelines, with citations.",
)

if __name__ == "__main__":
    collection()  # build or load the index before serving
    demo.launch()
