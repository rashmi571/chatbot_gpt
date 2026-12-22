from openai import OpenAI
from dotenv import load_dotenv
import os

#load environment variables
load_dotenv(override=True)

#read api key
API_KEY = os.getenv("OPENAI_API_KEY")

#check api key
if not API_KEY:
    raise ValueError("OpenAI API key is not found.")

#create openai client

client = OpenAI(api_key=API_KEY)

#function to call GPT model

def ask_question(question):

    response = client.responses.create(
        model = "gpt-5-mini",
        input = question
    )
    return response.output_text