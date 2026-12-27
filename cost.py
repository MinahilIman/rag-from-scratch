# cost.py: average tokens and price of one answer, over 10 questions
import json  # to read golden.json
import os  # to read the API key

from dotenv import load_dotenv  # loads the .env file
from google import genai  # Gemini library

from ask import ask  # the RAG function

INPUT_PRICE = 0.30  # US dollars per 1 million input tokens
OUTPUT_PRICE = 2.50  # US dollars per 1 million output tokens

load_dotenv()  # read .env
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])  # connect to Gemini
usage = []  # token counts of every answer
original = client.models.generate_content  # keep the real function


def tracked(**kwargs):  # same call, but remember the tokens
    response = original(**kwargs)  # ask Gemini
    usage.append(response.usage_metadata)  # save token counts
    return response  # give the answer back


client.models.generate_content = tracked  # use our version
with open("golden.json", encoding="utf-8") as f:  # open the questions
    questions = json.load(f)[::2]  # every 2nd one = 10 questions, mixed types

for item in questions:  # ask each question
    ask(client, item["question"])  # run the RAG

tokens_in = sum(u.prompt_token_count for u in usage) / len(usage)  # average input
tokens_out = sum((u.candidates_token_count or 0) + (u.thoughts_token_count or 0) for u in usage) / len(usage)  # average output
cost = (tokens_in * INPUT_PRICE + tokens_out * OUTPUT_PRICE) / 1_000_000  # price of one answer

print(f"Questions: {len(usage)}")  # how many were measured
print(f"Average input tokens: {tokens_in:.0f}")  # input
print(f"Average output tokens: {tokens_out:.0f}")  # output
print(f"Cost per answer: ${cost:.6f}")  # dollars
print(f"Cost per 1000 answers: ${cost * 1000:.2f}")  # easier to read