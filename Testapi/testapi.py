import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from apis.chatgpt_api import ChatGPTClient

def test_openai():
    print("Testing OpenAI API...")
    print(f"OPENAI_API_KEY set: {bool(os.environ.get('OPENAI_API_KEY'))}")
    
    c = ChatGPTClient()
    print("Client ready?", c.is_ready())
    
    if c.is_ready():
        try:
            result = c.summarize("ทดสอบสรุปข้อความภาษาไทย", lang="th")
            print("Summary result:", result)
            return True
        except Exception as e:
            print("Error:", e)
            return False
    else:
        print("Client not ready. Check OPENAI_API_KEY")
        return False

if __name__ == "__main__":
    test_openai()