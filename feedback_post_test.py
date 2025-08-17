import threading
import requests
import uuid
import time

BASE = "http://127.0.0.1:8000"
PROJECT_PATH = "/project/1/school-grading-system/"  # ajuste pra sua rota exata
URL = BASE + PROJECT_PATH
DATA = {'rating': '5', 'content': 'teste concorrencia'}

def make_session_with_cookies(visitor_id):
    s = requests.Session()
    # seta visitor_id cookie para simular mesmo visitante em duas requests
    s.cookies.set('visitor_id', visitor_id, domain='127.0.0.1')
    # faz GET para pegar csrftoken cookie (assumindo o template inclui csrf_token)
    r = s.get(URL)
    # agora o csrftoken (se existiu) estará em s.cookies (ou o form tem o csrf input)
    return s

def post_with_csrf(session):
    # obtém o csrftoken do cookie (nome padrão: csrftoken)
    csrf_token = session.cookies.get('csrftoken', '')
    headers = {
        'Referer': URL,
        'X-CSRFToken': csrf_token,
    }
    r = session.post(URL, data=DATA, headers=headers, allow_redirects=False)
    print("status:", r.status_code, "url:", r.url)
    # mostra parte do body/headers pra debug
    print(r.text[:200])

def concurrent_two(visitor_id):
    # cria duas sessions com o mesmo visitor_id cookie
    s1 = make_session_with_cookies(visitor_id)
    s2 = make_session_with_cookies(visitor_id)

    t1 = threading.Thread(target=post_with_csrf, args=(s1,))
    t2 = threading.Thread(target=post_with_csrf, args=(s2,))
    t1.start()
    # uma pausa curtinha para aumentar chance de overlap (ajuste)
    time.sleep(0.02)
    t2.start()
    t1.join()
    t2.join()

if __name__ == "__main__":
    vid = str(uuid.uuid4())
    print("using visitor_id:", vid)
    concurrent_two(vid)