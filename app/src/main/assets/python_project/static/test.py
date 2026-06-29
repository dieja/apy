import requests



# def fun1():
#     print('num1')
#     return 1

# def fun2():
#     print('num2')
#     return 2

# print(fun1(), '\n', fun2(), sep='')




ip = 'http://192.168.100.100'

url = f'{ip}:9876/api/init'
# # url = f'{ip}:9876/api/info'
# # url = f'{ip}:9876/api/task/stop/123'
# # url = f'{ip}:9876/api/task/info/24'
# # url = f'{ip}:9876/api/task/retry/1'
res = requests.get(url)
print(res.text.encode('utf8').decode('unicode_escape'))


# url = f'{ip}:9876/api/task/stop/1'
# res = requests.get(url)
# print(res.text.encode('utf8').decode('unicode_escape'))

# url = f'{ip}:9876/api/task/list'
# body = {}
# res = requests.post(url, json=body)
# print(res.text.encode('utf8').decode('unicode_escape'))


def create_task():
    url = f'{ip}:9876/api/upload'
    res = requests.post(url, files={'file': open('workflow.zip', 'rb')}).json()
    print(res)
    if res['code'] != 0:
        return
    url = f'{ip}:9876/api/task/create'
    body = {
        'workflow': {
            'content': [
                {
                    'step': 0,
                    'action': 'start',
                    'success_next': 5
                },
                {
                    'step': 1,
                    'action': 'clickImage',
                    'params': {
                        'image': '1.jpg',
                        'threshold': 0.8,
                        'duration': 200,
                        'index': 3
                    },
                    'success_next': 5,
                    'fail_next': 5
                },
                {
                    'step': 2,
                    'action': 'clickPoint',
                    'params': {
                        'x': 173,
                        'y': 872,
                        'duration': 200
                    },
                    'success_next': 5,
                    'fail_next': 5
                },
                {
                    'step': 3,
                    'action': 'assertColor',
                    'params': {
                        'pos': [265, 439],
                        'color': '#ffffff',
                        'offset': 5
                    },
                    'success_next': 5,
                    'fail_next': 5
                },
                {
                    'step': 4,
                    'action': 'swipe',
                    'params': {
                        'sx': 250,
                        'sy': 1600,
                        'ex': 800,
                        'ey': 1600,
                        'duration': 400
                    },
                    'success_next': 5,
                    'fail_next': 5
                },
                {
                    'step': 5,
                    'action': 'end',
                }
            ],
            'file': res['data']['filename']
        }
    }
    res = requests.post(url, json=body)
    print(res.text.encode('utf8').decode('unicode_escape'))
create_task()
