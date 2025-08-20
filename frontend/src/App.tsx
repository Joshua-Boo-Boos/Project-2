import { useState, useEffect } from 'react'
import './App.css'
import Joke from './components/Joke'
import SHA512 from 'crypto-js/sha512'

function App() {
  const [jokes, setJokes] = useState<Array<{id: number, joke_text: string}>>([]);
  const [inputUsername, setInputUsername] = useState('');
  const [inputPassword, setInputPassword] = useState('');
  const [username, setUsername] = useState('');
  const [loggedIn, setLoggedIn] = useState(false);
  
  const login = async () => {
    const loginAPIURL = 'http://192.168.1.210:8000/api/login';
    try {
      const response = await fetch(loginAPIURL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({username: SHA512(inputUsername).toString(), password: SHA512(inputPassword).toString()})
      });
      if (!response.ok) {
        throw new Error('Error loggin in');
      } else {
        const data = await response.json();
        if (data.success) {
          setUsername(() => inputUsername);
          console.log('Login successful');
          setLoggedIn(() => true);
          setInputUsername(() => '');
          setInputPassword(() => '');
        } else {
          alert('Login failed! Please check your username and password.');
          setLoggedIn(() => false);
          console.log('Login failed');
        }
      }
    } catch (error) {
      console.error('Error logging in:', error);
      setInputUsername(() => '');
      setInputPassword(() => '');
      setLoggedIn(false);
    }
  }
  const logout = () => {
    setUsername(() => '');
    setLoggedIn(() => false);
    console.log('Logged out successfully');
  }
  const getJokeTexts = async () => {
    const getJokeTextsAPIURL = `http://192.168.1.210:8000/api/getJokes`;
      try {
          const response = await fetch(getJokeTextsAPIURL);
          if (!response.ok) {
              throw new Error('Error retrieving joke text');
          } else {
              const data = await response.json();
              let joke_texts: Array<{id: number, joke_text: string}> = [];
              for (let i = 0; i < data.length; i++) {
                joke_texts.push(data[i]);
              }
              console.log('joke_texts', joke_texts);
              setJokes(joke_texts);
          }
      } catch (error) {
          console.error('Error fetching joke:', error);
      }
  }
  useEffect(() => {
    getJokeTexts();
  }, []);
  return (
    <div className="app-container">
      <div className="top-section-container">
        <h1>Funniest Jokes!</h1>
        <div className="login-logout-container">
          <input onChange={(e) => setInputUsername(e.target.value)} placeholder='Username' type="text" className="username-input" />
          <input onChange={(e) => setInputPassword(e.target.value)} placeholder='Password' type="text" className="username-input" />
          <button onClick={() => login()} disabled={loggedIn ? true : false} className="submit-login">Login</button>
          <button onClick={() => logout()} disabled={loggedIn ? false : true} className="logout">Logout</button>
        </div>
        <span style={{color: loggedIn ? 'green' : 'red'}} className="logged-in-status-span">{loggedIn ? `Logged in: ${username}` : 'Not logged in'}</span>
      </div>
      <div className="jokes-container">
        {jokes.map(joke => (
          <Joke key={joke.id} id={joke.id} jokeText={joke.joke_text} loggedIn={loggedIn}/>
        ))}
      </div>
    </div>
  )
}

export default App
