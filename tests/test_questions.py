"""
Starter evaluation dataset.

Replace the sample questions with questions that match your chosen public PDFs.
Use 10 answerable and 5 unanswerable questions, as required by the project brief.
Do not claim a question is answerable unless the selected document actually contains it.
"""
EVALUATION_QUESTIONS = [
    {"question": "What is the document's main subject?", "answerable": True},
    {"question": "Which section describes the policy scope?", "answerable": True},
    {"question": "Who does this policy apply to?", "answerable": True},
    {"question": "What procedure does the document describe?", "answerable": True},
    {"question": "What responsibilities are listed?", "answerable": True},
    {"question": "What conditions or exceptions are mentioned?", "answerable": True},
    {"question": "What dates or deadlines are stated?", "answerable": True},
    {"question": "What steps must a person follow?", "answerable": True},
    {"question": "What terms are defined in the document?", "answerable": True},
    {"question": "What does the final relevant section explain?", "answerable": True},
    {"question": "What is the CEO's home address?", "answerable": False},
    {"question": "What is the CEO's personal phone number?", "answerable": False},
    {"question": "What was the company's profit last year?", "answerable": False},
    {"question": "What is the weather tomorrow?", "answerable": False},
    {"question": "Who will win the next election?", "answerable": False},
]
