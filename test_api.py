import requests
import json

# Test the API endpoint
def test_process_text():
    url = "http://localhost:8000/process-text"
    
    # Test cases
    test_cases = [
        {
            "text": "Please summarize this research paper about machine learning",
            "context": ""
        },
        {
            "text": "Can you explain what neural networks are?",
            "context": ""
        },
        {
            "text": "Define the term 'backpropagation'",
            "context": ""
        },
        {
            "text": "Explain this equation: E = mc²",
            "context": ""
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i} ---")
        print(f"Input: {test_case['text']}")
        
        try:
            response = requests.post(url, json=test_case)
            if response.status_code == 200:
                result = response.json()
                print(f"Intent: {result['intent']}")
                print(f"Agent Used: {result['agent_used']}")
                print(f"Response: {result['response']}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        except requests.exceptions.ConnectionError:
            print("Error: Could not connect to the API. Make sure the server is running.")
            break

if __name__ == "__main__":
    test_process_text() 