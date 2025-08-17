import threading, requests, time

URL = "http://127.0.0.1:8000/project/1/school-grading-system/"  # ajuste
DATA = {'rating': '5', 'content': 'teste concorrencia'}

def post():
    r = requests.post(URL, data=DATA)
    print(r.status_code, r.url)
    print(r.text[:200])

threads = [threading.Thread(target=post) for _ in range(2)]
for t in threads: t.start()
for t in threads: t.join()