import json
import os
from dotenv import load_dotenv
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
import re

load_dotenv()

from retriever import RuleRetriever

retriever = RuleRetriever()


# Load schema
with open("./schema/schema.json", "r") as f:
    schema = json.load(f)

schema_text = json.dumps(schema, indent=2)

llm = HuggingFaceEndpoint(
    repo_id="Qwen/Qwen3-4B-Instruct-2507",
    huggingfacehub_api_token=os.getenv("HUGGINGFACE_API_KEY"),
    task="text-generation",
    max_new_tokens=2000,
    temperature=0.0,
)

chat_model = ChatHuggingFace(llm=llm)

def extract_json(text: str):
    """
    Extract the first JSON object from LLM output.
    """
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON object found in model response.")
    return match.group(0)

def generate_corep_json(user_input: str):
    retrieved_rules = retriever.retrieve(user_input, k=3)
    rules_text = "\n\n".join(retrieved_rules)

    prompt = f"""
    You are a regulatory reporting assistant.

    Use the retrieved PRA rules below to fill the COREP template.

    Retrieved rules:
    {rules_text}

    Scenario:
    {user_input}

    Amount interpretation:
        - k = thousand
        - m = million
        - b = billion
        - Return full integer values in GBP.    
    If a value is not provided in the scenario, set "value" to null. Do not guess or invent numbers.
    Justifications must explain the regulatory classification of the capital. Do not explain numeric conversions or unit parsing.
    Justifications must:
        - Be short (1 -2 sentences)
        - Explain regulatory classification only
        - Not list detailed instrument components
        - Not explain numeric conversions
        - Not repeat full rule text
    Rule references must use rule identifiers, not full paragraphs.
    For the TOTAL field:
        Do not calculate the TOTAL field.
        Set TOTAL value to null.
        The system will calculate it.
        Justification must state that total own funds is the sum of CET1, AT1, and Tier 2.
        Use rule references Own Funds 2.1 and Own Funds 2.2.
        Do not mention ancillary own funds.
    


    
    
    



    Return JSON strictly matching this schema:

    {schema_text}

    Return only valid JSON.
    """
    response = chat_model.invoke(prompt)
    raw_output = response.content
    
    try:
        json_text = extract_json(raw_output)
        return json.loads(json_text)
    except Exception as e:
        print("\nModel returned invalid JSON:\n")
        print(raw_output)
        raise e