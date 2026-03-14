
import json
import os
import sys

try:
    from openai import OpenAI
except ImportError:
    print("Please install openai: pip install openai")
    sys.exit(1)

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

PROMPTS_FILE = os.path.join(os.path.dirname(__file__), "prompts.json")
LOG_FILE = os.path.join(os.path.dirname(__file__), "route_log.jsonl")

try:
    with open(PROMPTS_FILE, "r", encoding="utf-8") as f:
        SYSTEM_PROMPTS = json.load(f)
except FileNotFoundError:
    SYSTEM_PROMPTS = {}


def classify_intent(message: str) -> dict:
    classifier_prompt = (
        "Your task is to classify the user's intent. Based on the user message below, "
        "choose one of the following labels: code, data, writing, career, unclear. "
        "Respond with a single JSON object containing two keys: 'intent' (the label you chose) "
        "and 'confidence' (a float from 0.0 to 1.0, representing your certainty). "
        "Do not provide any other text or explanation."
    )

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": classifier_prompt},
                {"role": "user", "content": message}
            ],
            response_format={"type": "json_object"}
        )
        
        raw_json_str = response.choices[0].message.content
        intent_data = json.loads(raw_json_str)
        
        intent = intent_data.get("intent", "unclear")
        confidence = float(intent_data.get("confidence", 0.0))
        
        return {
            "intent": intent,
            "confidence": confidence
        }

    except Exception as e:
        print(f"[Warning] Failed to classify intent: {e}")
        return {
            "intent": "unclear",
            "confidence": 0.0
        }


def route_and_respond(message: str, intent: dict) -> str:
    intent_label = intent.get("intent", "unclear")
    confidence = intent.get("confidence", 0.0)
    
    if intent_label not in SYSTEM_PROMPTS or intent_label == "unclear" or confidence < 0.5:
        final_response = "I'm not quite sure how to help with that. Are you asking for help with coding, data analysis, writing, or career advice?"
    else:
        system_prompt = SYSTEM_PROMPTS[intent_label]
        
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ]
            )
            final_response = response.choices[0].message.content
        except Exception as e:
            final_response = f"I'm sorry, I encountered an error while generating a response: {e}"

    log_entry = {
        "intent": intent_label,
        "confidence": confidence,
        "user_message": message,
        "final_response": final_response
    }
    
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry) + "\n")
        
    return final_response


def main():
    test_messages = [
        "how do i sort a list of objects in python?",
        "what's the average of these numbers: 12, 45, 23, 67, 34",
        "This paragraph sounds awkward, can you help me fix it?",
        "I'm preparing for a job interview, any tips?",
        "Can you write me a poem about clouds?"
    ]
    
    for msg in test_messages:
        print(f"\nUser: {msg}")
        
        intent_result = classify_intent(msg)
        print(f"Classification: {intent_result}")
        
        response = route_and_respond(msg, intent_result)
        print(f"Assistant: {response}")


if __name__ == "__main__":
    main()

