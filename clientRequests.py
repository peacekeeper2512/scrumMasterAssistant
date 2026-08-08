import requests

def send_query(query, thread_id):
    url = "http://127.0.0.1:8000/agent/chat"
    payload = {
        "thread_id": thread_id,
        "message": query
    }
    try:
       response =  requests.post(url, json=payload, timeout=10)

       response.raise_for_status()

       return response.json()
    
    except requests.exceptions.RequestException as e:
        print(f"Network or HTTP error occurred: {e}")
        raise

def monitor():
    url = "http://127.0.0.1:8000/"
    return requests.get(url=url)


def create_new_connection():
    url = "http://127.0.0.1:8000/get_new_connection/"
    return requests.get(url=url)