import requests

user_message = "Can you tell me about black holes in 3-4 lines"

request_message = {"message": user_message}

url = "https://ibrahimahmed27.app.n8n.cloud/webhook/a7bee255-2f10-4216-a622-47d2cb835eb9"

response = requests.post(url, json=request_message)

print(response.status_code)

print(response.json()[0]["output"])