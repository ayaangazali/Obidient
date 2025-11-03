"""
Example usage of the new Unsiloed AI document upload and chat flow.

This script demonstrates how documents are processed end-to-end.
"""

import requests
import json
import time

# Configuration
BASE_URL = "http://localhost:8000"
TASK_ID = "demo-task-001"
PDF_FILE = "path/to/your/document.pdf"


def upload_document():
    """Upload and process a document through Unsiloed AI."""
    print("📤 Uploading document...")
    
    with open(PDF_FILE, 'rb') as f:
        files = {'file': f}
        response = requests.post(
            f"{BASE_URL}/documents/?task_id={TASK_ID}",
            files=files
        )
    
    if response.status_code == 200:
        result = response.json()
        print("\n✅ Document uploaded successfully!")
        print(f"   ID: {result['id']}")
        print(f"   Filename: {result['filename']}")
        print(f"   Ingested: {result['ingested']}")
        
        print("\n📊 Extracted Data:")
        print(json.dumps(result['extraction'], indent=2)[:500] + "...")
        
        print("\n🤖 AI Analysis:")
        print(json.dumps(result['ai_analysis'], indent=2)[:500] + "...")
        
        print("\n📈 Metrics:")
        print(json.dumps(result['metrics'], indent=2)[:300] + "...")
        
        return result['id']
    else:
        print(f"❌ Upload failed: {response.status_code}")
        print(response.text)
        return None


def ask_question(question):
    """Ask a question about uploaded documents."""
    print(f"\n💬 Asking: {question}")
    
    # Create chat
    response = requests.post(
        f"{BASE_URL}/chat/?task_id={TASK_ID}",
        json={"message": question}
    )
    
    if response.status_code != 200:
        print(f"❌ Chat failed: {response.status_code}")
        return
    
    result = response.json()
    chat_id = result['chat_id']
    print(f"   Chat ID: {chat_id}")
    print(f"   Status: {result['status']}")
    
    # Poll for completion
    print("\n⏳ Waiting for response...")
    for i in range(60):  # 60 seconds max
        time.sleep(1)
        
        status_response = requests.get(f"{BASE_URL}/chat/{chat_id}/status")
        status = status_response.json()
        
        print(f"   [{i+1}s] {status['message']} ({status['progress']}%)")
        
        if status['status'] in ['completed', 'failed']:
            break
    
    # Get final result
    result_response = requests.get(f"{BASE_URL}/chat/{chat_id}")
    result = result_response.json()
    
    if result['status'] == 'completed':
        print("\n✅ Response received!")
        print("\n" + "="*80)
        print(result['response'])
        print("="*80)
        
        if result.get('citations'):
            print("\n📚 Citations:")
            for cite in result['citations'][:3]:
                print(f"  • {cite.get('filename', 'Unknown')} - Page {cite.get('page', 'N/A')}")
                print(f"    {cite.get('snippet', '')[:100]}...")
        
        if result.get('reasoning_log'):
            reasoning = result['reasoning_log']
            if reasoning.get('sub_queries'):
                print(f"\n🔍 Sub-queries analyzed: {len(reasoning['sub_queries'])}")
                for sq in reasoning['sub_queries'][:3]:
                    print(f"  • {sq}")
    else:
        print(f"\n❌ Chat failed: {result.get('status')}")


def main():
    """Run complete demo flow."""
    print("=" * 80)
    print("UNSILOED AI DOCUMENT PROCESSING DEMO")
    print("=" * 80)
    
    # Step 1: Upload document
    doc_id = upload_document()
    
    if not doc_id:
        print("\n❌ Upload failed, cannot continue")
        return
    
    print("\n⏳ Waiting 2 seconds for indexing to complete...")
    time.sleep(2)
    
    # Step 2: Ask various questions
    questions = [
        "What is the company's revenue?",
        "What are the main financial risks?",
        "Summarize the key metrics",
        "Are there any compliance issues?",
        "What's the EBITDA margin?"
    ]
    
    for question in questions:
        ask_question(question)
        print("\n" + "-"*80 + "\n")
        time.sleep(1)  # Be nice to the API
    
    print("\n🎉 Demo complete!")


if __name__ == "__main__":
    # Update PDF_FILE path before running
    if PDF_FILE == "path/to/your/document.pdf":
        print("⚠️  Please update PDF_FILE variable with actual file path")
    else:
        main()
