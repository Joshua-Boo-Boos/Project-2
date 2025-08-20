import { useState, useEffect } from 'react'
import './Joke.css'

interface JokeProps {
    id: number;
    jokeText: string;
    loggedIn: boolean;
}

function Joke({id, jokeText, loggedIn}: JokeProps) {

    const [answerToCheck, setAnswerToCheck] = useState('');
    const [likes, setLikes] = useState(0);
    const [dislikes, setDislikes] = useState(0);
    const [likedOrDisliked, setLikedOrDisliked] = useState(false);
    const [likedJoke, setLikedJoke] = useState(false);
    const [dislikedJoke, setDislikedJoke] = useState(false);
    const [answer, setAnswer] = useState<string | null>(null);
    const [obtainedAnswer, setObtainedAnswer] = useState(false);
    const [submittedAnswer, setSubmittedAnswer] = useState(false);

    const likeJoke = async () => {
        const likeJokeURL = `http://192.168.1.210:8000/api/likeJoke`;
        try {
            const response = await fetch(likeJokeURL, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({id: id})
            })
            if (!response.ok) {
                throw new Error('Error liking joke');
            } else {
                const data = await response.json();
                if (!data.likes) {
                    throw new Error('No likes and dislikes information has been returned from the server. Database error?');
                } else {
                    setLikes(data.likes);
                console.log('Joke liked successfully. Response:', data);
                setLikedOrDisliked(() => true);
                setLikedJoke(() => true);
                }
            }
        } catch (error) {
            console.error('Error liking joke:', error);
        }
    }
    const dislikeJoke = async () => {
        const dislikeJokeURL = `http://192.168.1.210:8000/api/dislikeJoke`;
        try {
            const response = await fetch(dislikeJokeURL, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({id: id})
            })
            if (!response.ok) {
                throw new Error('Error disliking joke');
            } else {
                const data = await response.json();
                if (!data.dislikes) {
                    throw new Error('No likes and dislikes information has been returned from the server. Database error?');
                } else {
                    setDislikes(data.dislikes);
                console.log('Joke disliked successfully. Response:', data);
                setLikedOrDisliked(() => true);
                setDislikedJoke(() => true);
                }
            }
        } catch (error) {
            console.error('Error disliking joke:', error);
        }
    }
    const getLikesDislikes = async () => {
        const getLikesDislikesURL = `http://192.168.1.210:8000/api/getLikesDislikes/${id}`;
        try {
            const response = await fetch(getLikesDislikesURL);
            if (!response.ok) {
                throw new Error('Error retrieving likes and dislikes');
            } else {
                const data = await response.json();
                setLikes(data.likes);
                setDislikes(data.dislikes);
            }
        } catch (error) {
            console.log('Error fetching likes and dislikes:', error);
        }
    }
    useEffect(() => {
        getLikesDislikes();
    }, [])
    const submitAnswer = async () => {
        setSubmittedAnswer(() => true);
        const checkAnswerURL = 'http://192.168.1.210:8000/api/checkAnswer';
        console.log(JSON.stringify({id, answerToCheck}));
        try {
            const response = await fetch(checkAnswerURL, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({id: id, answer: answerToCheck})
            });
            if (!response.ok) {
                throw new Error('Error submitting answer');
            } else {
                const data = await response.json();
                console.log('Answer submitted successfully. Response:', data);
                if (data.correct) {
                    alert('Correct answer!');
                } else {
                    alert('Incorrect answer. Try again!');
                }
            }
        } catch (error) {
            console.error('Error submitting answer:', error);
        }
    }
    const getAnswer = async() => {
        const getAnswerURL = `http://192.168.1.210:8000/api/getAnswer/${id}`;
        try {
            const response = await fetch(getAnswerURL);
            if (!response.ok) {
                throw new Error('Error fetching answer');
            } else {
                const data = await response.json();
                if (data.answer) {
                    const correctAnswer = data.answer;
                    setAnswer(correctAnswer);
                    setObtainedAnswer(true);
                }
            }
        } catch (error) {
            console.error('Error fetching answer:', error);
        }
    }
    return (
        <div style={{backgroundColor: likedJoke ? 'darkgreen' : (dislikedJoke ? 'red' : 'rgb(80,80,80)')}} className="joke-container">
            <div className="likes-dislikes-container">
                <span className="likes-span">Likes: {likes}</span>
                <span className="dislikes-span">Dislikes: {dislikes}</span>
            </div>
            <h2 className="joke-header">{jokeText}</h2>
            {obtainedAnswer && (<div className="answer-div"><span className='span-actual-answer'>{answer}</span></div>)}
            <div className="answer-markup">
                <input onChange={(e) => setAnswerToCheck(e.target.value)} type="text" className="client-input" />
                <button disabled={(!loggedIn || obtainedAnswer || submittedAnswer) && true} onClick={() => submitAnswer()} className="submit-answer">Submit</button>
                <button disabled={obtainedAnswer && true} onClick={() => getAnswer()} className="get-answer-button">Get Answer</button>
            </div>
            <div className="like-dislike-buttons">
                <button disabled={(!loggedIn || likedOrDisliked) && true} onClick={() => likeJoke()} className="like-button">Like</button>
                <button disabled={(!loggedIn || likedOrDisliked) && true} onClick={() => dislikeJoke()} className="dislike-button">Dislike</button>
            </div>
        </div>
    )
}

export default Joke