# eval.py: measure recall@5 of the search on the golden questions
import json  # to read .json files
import os  # to read the API key

from dotenv import load_dotenv  # loads the .env file
from google import genai  # Gemini library

from ask import TOP_K, build_index, cosine, embed  # reuse code from the RAG


def search(vector, chunks):  # find the chunks closest in meaning
    ranked = sorted(chunks, key=lambda c: cosine(vector, c["vector"]), reverse=True)  # best first
    return ranked[:TOP_K]  # keep the top 5


def is_found(source, top_chunks):  # did search bring back this answer?
    for chunk in top_chunks:  # look at each retrieved chunk
        same_file = chunk["file"] == source["file"]  # correct document?
        has_quote = source["quote"].lower() in chunk["text"].lower()  # answer text inside?
        if same_file and has_quote:  # both must be true
            return True  # found
    return False  # not found


load_dotenv()  # read .env
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])  # connect to Gemini
chunks = build_index(client)  # load the index, rebuild it if documents changed
with open("golden.json", encoding="utf-8") as f:  # open the 20 questions
    golden = json.load(f)  # load them

questions = [q for q in golden if q["sources"]]  # must_refuse has no source, so skip it
vectors = embed(client, [q["question"] for q in questions], "RETRIEVAL_QUERY")  # embed questions

hits = 0  # number of passed questions
by_type = {}  # [passed, total] for each question type
misses = ""  # list of failed questions
for item, vector in zip(questions, vectors):  # each question with its vector
    top = search(vector, chunks)  # get the top 5 chunks
    found = all(is_found(s, top) for s in item["sources"])  # every needed fact found?
    score = by_type.setdefault(item["type"], [0, 0])  # counter for this type
    score[0] += found  # add 1 if passed
    score[1] += 1  # add 1 to total
    hits += found  # add to overall score
    if not found:  # if it failed
        ids = ", ".join(c["id"] for c in top)  # what came back instead
        misses += f"- {item['question']}\n  got: {ids}\n"  # write it down

report = f"## recall@5 = {hits}/{len(questions)} = {hits / len(questions):.2f}\n"  # total score
for kind, (passed, total) in by_type.items():  # each type
    report += f"- {kind}: {passed}/{total}\n"  # its score
report += "\nMisses:\n" + misses  # add failed questions

print(report)  # show on screen
with open("results.md", "w", encoding="utf-8") as f:  # create results.md
    f.write(report)  # save the report