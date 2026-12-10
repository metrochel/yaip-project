import { useState, useEffect } from "react";
import { Spacer } from "./util/common";
import { Question } from "./util/quizcards.jsx";
import { useLocation, useNavigate } from "react-router-dom";

function Questions({ quiz, results }) {
    console.log(quiz);
    console.log(results);
    const quizElements = quiz.map((q, i) => {
        const correct = results[i] === q.question.id;
        let correctText;
        if (correct) {
            correctText = <em className="correct-text">Правильно</em>
        } else {
            correctText = <em className="incorrect-text">Неправильно</em>
        }
        return <>
            <h2>Вопрос {i + 1} - {correctText}</h2>
            <Question key={q.question.id} question={i} quiz={quiz} answer={results[i]} />
            <Spacer />
        </>
    });

    return <>{quizElements}</>;
}

function Results({ quiz, results }) {
    let correct = [];
    let incorrect = [];

    for (let i = 0; i < quiz.length; i++) {
        const question = quiz[i];
        if (results[i] === question.question.id)
            correct.push(question);
        else
            incorrect.push(question);
    }

    return <>
        <h3>Итого:</h3>
        <ul>
            <li className="correct-text">Правильно: {correct.length}</li>
            <li className="incorrect-text">Неправильно: {incorrect.length}</li>
        </ul>
    </>;
}

function ReturnToTestBtn() {
    const navigate = useNavigate();

    return <button className="nav-button"
        onClick={() => {
            const test = JSON.parse(sessionStorage.currentTest);
            navigate(`/test/${test.id}`);
        }}>Вернуться к тесту</button>
}

export default function QuizCompleteApp() {
    const loc = useLocation();
    const results = loc.state;

    const [quiz, setQuiz] = useState([]);
    const [testData, setTestData] = useState({});

    useEffect(() => {
        setQuiz(JSON.parse(sessionStorage.quiz));
        setTestData(JSON.parse(sessionStorage.currentTest));
    }, []);

    document.title = `${testData.name} | Результаты`;

    return <main>
        <h1>Результаты</h1>
        <Spacer />
        <Questions quiz={quiz} results={results} />
        <Results quiz={quiz} results={results} />
        <ReturnToTestBtn />
    </main>;
}