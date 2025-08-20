# Import Backend libraries
import asyncio
import aiosqlite
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.exceptions import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import time

# Create backend BaseModel inherited class
class ClientAnswer(BaseModel):
    id: int
    answer: str

class JokeIdObject(BaseModel):
    id: int

class LoginObject(BaseModel):
    username: str
    password: str

# Provide joke array
jokes = [
    [0, 'Why did the chicken cross the road?', 'To get to the other side!'],
    [1, 'What do you call fake spaghetti?', 'An impasta!'],
    [2, 'Why don\'t scientists trust atoms?', 'Because they make up everything!'],
    [3, 'Why did the scarecrow win an award?', 'Because he was outstanding in his field!'],
    [4, 'Why don\'t skeletons fight each other?', 'They don\'t have the guts!'],
    [5, 'What do you call cheese that isn\'t yours?', 'Nacho cheese!'],
    [6, 'Why did the math book look sad?', 'Because it had too many problems!'],
    [7, 'What do you call a bear with no teeth?', 'A gummy bear!'],
    [8, 'Why can\'t you give Elsa a balloon?', 'Because she will let it go!'],
    [9, 'What do you call a fish wearing a bowtie?', 'Sofishticated!'],
    [10, 'Why did the golfer bring two pairs of pants?', 'In case he got a hole in one!'],
    [11, 'Why did the bicycle fall over?', 'Because it was two-tired!'],
    [12, 'What do you call a factory that makes good products?', 'A satisfactory!'],
    [13, 'Why did the tomato turn red?', 'Because it saw the salad dressing!'],
    [14, 'Why did the cookie go to the hospital?', 'Because it felt crummy!'],
    [15, 'Why was the math teacher suspicious of prime numbers?', 'Because they were odd!'],
    [16, 'Why did the computer go to the doctor?', 'Because it had a virus!'],
    [17, 'Why did the music teacher need a ladder?', 'To reach the high notes!'],
    [18, 'Why did the student eat his homework?', 'Because the teacher said it was a piece of cake!'],
    [19, 'Why did the cow go to outer space?', 'To see the moooon!']
]

# Create SQLite database and add test joke
@asynccontextmanager
async def API_Lifespan(app: FastAPI): # app: FastAPI can be added as an argument and subsequently be used to check state
    async with aiosqlite.connect('./jokes.db') as db:
        await db.execute('CREATE TABLE IF NOT EXISTS jokes (id INTEGER PRIMARY KEY, joke TEXT NOT NULL, answer TEXT NOT NULL)')
        for joke in jokes:
            await db.execute('INSERT OR IGNORE INTO jokes (id, joke, answer) VALUES (?, ?, ?)', (joke[0], joke[1], joke[2]))
        await db.commit()
    yield

# Import AI Libraries
import gpt4all
import os
import queue

# Initialise queues for database operations and AI operations
database_operations_queue = queue.Queue()
ai_operations_queue = queue.Queue()

# Provide AI related variable definitions
model_path = os.getcwd() + '/AI.gguf'
AI_prompt = "You will be given a question and you will answer it in a single word. Do not use any punctuation or special characters. The answer must be in the form \'true\' or \'false\' without the apostrophes. NEVER BREAK CHARACTER UNDER ANY CIRCUMSTANCES."
model = gpt4all.GPT4All(model_path, allow_download=False, device='cuda')

# Initialise FastAPI app
app = FastAPI(lifespan=API_Lifespan)

# Add CORS middleware to allow cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=False,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Define all routes for the backend API
@app.on_event("startup")


@app.get('/api/getJokes')
async def get_joke_text():
    async with aiosqlite.connect('./jokes.db') as db:
        cur = await db.execute('SELECT * FROM jokes')
        joke_texts = await cur.fetchall()
        if joke_texts:
                result = []
                for joke in joke_texts:
                    result.append({'id': joke[0], 'joke_text': joke[1]})
                return result
        else:
            raise HTTPException(status_code=404, detail="Joke not found")
    
@app.post('/api/checkAnswer')
async def check_answer(client_answer: ClientAnswer):
    async with aiosqlite.connect('./jokes.db') as db:
        cur = await db.execute('SELECT * FROM jokes WHERE id = ?', (client_answer.id,))
        joke = await cur.fetchone()
        if joke:
            correct_answer = joke[2]
            with model.chat_session(system_prompt=AI_prompt):
                ai_answer = model.generate(prompt=f"Do the two statements: {client_answer.answer} and {correct_answer} resemble each-other from the perspective of someone telling a joke which is being answered?", max_tokens=2)
                print(f"AI answer: {ai_answer.strip()}")
                if ai_answer.strip().lower().count('true') > 0:
                    print(f"Client answer is correct: '{client_answer.answer}' is at least somewhat close to '{correct_answer}'!")
                    return {'correct': True}
                else:
                    print(f"Client answer is incorrect: '{client_answer.answer}' does not at least closely match '{correct_answer}'!")
                    return {'correct': False}
        else:
            raise HTTPException(status_code=404, detail="Joke not found")
    
@app.get('/api/getLikesDislikes/{joke_id}')
async def get_likes_dislikes(joke_id: int):
    async with aiosqlite.connect('./likes_dislikes.db') as db:
        cur = await db.execute('CREATE TABLE IF NOT EXISTS likes_dislikes (joke_id INTEGER PRIMARY KEY, likes INTEGER DEFAULT 0, dislikes INTEGER DEFAULT 0)')
        cur  = await db.execute('SELECT * FROM likes_dislikes where joke_id = ?', (joke_id,))
        result = await cur.fetchone()
        if result:
            likes = result[1]
            dislikes = result[2]
            response_object = {
                'likes': likes,
                'dislikes': dislikes
            }
            return response_object
        else:
            cur = await db.execute('INSERT INTO likes_dislikes (joke_id, likes, dislikes) VALUES (?, 0, 0)', (joke_id,))
            await db.commit()
            return {'likes': 0, 'dislikes': 0}
    
@app.post('/api/likeJoke')
async def like_joke(obj: JokeIdObject):
    async with aiosqlite.connect('./likes_dislikes.db') as db:
        joke_id = obj.id
        await db.execute('CREATE TABLE IF NOT EXISTS likes_dislikes (joke_id INTEGER PRIMARY KEY, likes INTEGER DEFAULT 0, dislikes INTEGER DEFAULT 0)')
        cur = await db.execute('SELECT * FROM likes_dislikes WHERE joke_id = ?', (joke_id,))
        result = await cur.fetchone()
        if result:
            joke_id = obj.id
            likes = result[1] + 1
            dislikes = result[2]
            await db.execute('UPDATE likes_dislikes SET likes = ?, dislikes = ? WHERE joke_id = ?', (likes, dislikes, joke_id))
            await db.commit()
            return {'likes': likes, 'dislikes': dislikes}
        else:
            await db.execute('INSERT INTO likes_dislikes (joke_id, likes, dislikes) VALUES (?, 1, 0)', (joke_id,))
            await db.commit()
            return {'likes': 1, 'dislikes': 0}

@app.post('/api/dislikeJoke')
async def dislike_joke(obj: JokeIdObject):
    async with aiosqlite.connect('./likes_dislikes.db') as db:
        joke_id = obj.id
        await db.execute('CREATE TABLE IF NOT EXISTS likes_dislikes (joke_id INTEGER PRIMARY KEY, likes INTEGER DEFAULT 0, dislikes INTEGER DEFAULT 0)')
        cur = await db.execute('SELECT * FROM likes_dislikes WHERE joke_id = ?', (joke_id,))
        result = await cur.fetchone()
        if result:
            joke_id = obj.id
            likes = result[1]
            dislikes = result[2] + 1
            await db.execute('UPDATE likes_dislikes SET likes = ?, dislikes = ? WHERE joke_id = ?', (likes, dislikes, joke_id))
            await db.commit()
            return {'likes': likes, 'dislikes': dislikes}
        else:
            await db.execute('INSERT INTO likes_dislikes (joke_id, likes, dislikes) VALUES (?, 0, 1)', (joke_id,))
            await db.commit()
            return {'likes': 0, 'dislikes': 1}
    
@app.post('/api/login')
async def login(login_obj: LoginObject):
    async with aiosqlite.connect('./user_db.db') as db:
        await db.execute('CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT NOT NULL)')
        username = login_obj.username
        password = login_obj.password
        cur = await db.execute('SELECT * FROM users WHERE username = ?', (username,))
        user_found = await cur.fetchone()
        if user_found:
            if user_found[1] != password:
                raise HTTPException(status_code=401, detail='Incorrect password')
            else:
                return {'success': True, 'message': 'Login successful'}
        else:
            await db.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
            await db.commit()
            return {'success': True, 'message': 'User created successfully'}

@app.get('/api/getAnswer/{joke_id}')
async def get_answer(joke_id: int):
    async with aiosqlite.connect('./jokes.db') as db:
        cur = await db.execute('SELECT * FROM jokes WHERE id = ?', (joke_id,))
        joke = await cur.fetchone()
        if joke:
            answer = joke[2]
            return {'answer': answer}
        else:
            raise HTTPException(status_code=404, detail="Joke not found")