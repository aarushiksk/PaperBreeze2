from transformers import pipeline
import torch

intent_classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

INTENT_CLASSES=['summarize','explaination','define_term','explain_equation','Other']


def classify_intent(text):
    result=intent_classifier(text,INTENT_CLASSES)
    top_intent=result['labels'][0] 
    return top_intent

print(classify_intent('what is this?'))
