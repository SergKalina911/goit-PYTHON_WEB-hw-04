# goit-PYTHON_WEB-hw-04

Homework 04 in GoIT learning. Python_Web Modul 4

# Домашнє завдання №4

## Структура проекту

project/

├── main.py
├── index.html
├── message.html
├── error.html
├── style.css
├── logo.png
├── storage/
│ └── data.json
├── README.md
└── Dockerfile

## Оригінальний опис

---

Ваша мета реалізувати найпростіший веб-додаток. За основу взяти наступні файли.
(https://drive.google.com/file/d/1WYxNO5ymmkH0yMY0cJUgtzE0rcKC1njP/view)

За аналогією з розглянутим прикладом у конспекті, створіть веб-додаток з маршрутизацією для двох html сторінок: index.html та message.html.

Також:

1. Обробіть під час роботи програми статичні ресурси: style.css, logo.png;
2. Організуйте роботу з формою на сторінці message.html;
3. У разі виникнення помилки 404 Not Found повертайте сторінку error.html
4. Ваша програма працює на порту 3000

Для роботи з формою створіть Socket сервер на порту 5000. Алгоритм роботи такий. Ви вводите дані у форму, вони потрапляють у ваш веб-додаток, який пересилає його далі на обробку за допомогою socket (протокол UDP), Socket серверу. Socket сервер переводить отриманий байт-рядок у словник і зберігає його в json файл data.json в папку storage.

Формат запису файлу data.json наступний:

{
"2022-10-29 20:20:58.020261": {
"username": "krabaton",
"message": "First message"
},
"2022-10-29 20:21:11.812177": {
"username": "Krabat",
"message": "Second message"
}
}

Де ключ кожного повідомлення - це час отримання повідомлення: datetime.now(). Тобто кожне нове повідомлення від веб-програми дописується до файлу storage/data.json з часом отримання.

Використовуйте для створення вашої веб-програми один файл main.py.

## Запустіть HTTP сервер і Socket сервер у різних потоках.

## Функціонал

- HTTP сервер на порту 3000
- UDP Socket сервер на порту 5000
- Збереження повідомлень у `storage/data.json`
- Обробка помилок 404 → `error.html`

## Запуск локально

```bash
python main.py

```

# Додаткове завдання

## Оригінальний опис

---

Це додаткове завдання і його можна не виконувати для здачі цього домашнього завдання.

1. Створіть Dockerfile та запустіть ваш додаток як Docker-контейнер
2. За допомогою механізму voluemes, зберігайте дані з storage/data.json не всередині контейнера

ПІДКАЗКА
Щоб реалізувати механізм voluemes вам необхідно при старті програми перевіряти існування каталогу storage та файлу data.json. І якщо вони відсутні, тоді створити їх.

---

## Docker

- Створено Dockerfile
- Використовується volume для збереження storage/data.json поза контейнером

## Запуск контейнера

docker build -t simple-web-app .
docker run -p 3000:3000 -p 5000:5000 -v ${PWD}/storage:/app/storage simple-web-app

• -p 3000:3000 → проброс порту HTTP сервера
• -p 5000:5000 → проброс порту UDP сокета
• -v ${PWD}/storage:/app/storage simple-web-app → монтування локальної папки для збереження даних
поза контейнером (для Windows)

## Зупинка контейнера

docker ps # знайти ID або ім’я контейнера
docker stop <container_id_or_name>

---

## Dockerfile

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY . /app

# Перевірка каталогу storage та файлу data.json
RUN mkdir -p /app/storage && touch /app/storage/data.json

EXPOSE 3000 5000

CMD ["python", "main.py"]

```
