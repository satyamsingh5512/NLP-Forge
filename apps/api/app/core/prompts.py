def build_summary_prompt(text: str, max_sentences: int) -> str:
    return (
        f"Summarize the following text in {max_sentences} sentences or fewer. "
        "Be concise and capture the main points. Return only the summary, no preamble.\n\n"
        f"Text:\n{text}"
    )
