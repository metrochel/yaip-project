import { useState, useEffect } from "react";
import { Spacer } from "./util/common";
import { Question } from "./util/quizcards.jsx";
import { useLocation, useNavigate } from "react-router-dom";
import './style/quizstyle.css';

function Questions({ quiz, results }) {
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
    let correct = 0;

    for (let i = 0; i < quiz.length; i++) {
        const question = quiz[i];
        if (results[i] === question.question.id)
            correct++;
    }
    
    const percentage = (correct / quiz.length) * 100;
    const correctStr = percentage.toFixed(0) + "%";

    let resultClass;
    if (percentage >= 0 && percentage < 20) {
        resultClass = "result1";
    } else if (percentage >= 20 && percentage < 40) {
        resultClass = "result2";
    } else if (percentage >= 40 && percentage < 60) {
        resultClass = "result3";
    } else if (percentage >= 60 && percentage < 80) {
        resultClass = "result4";
    } else if (percentage >= 80 && percentage < 100) {
        resultClass = "result5";
    } else if (percentage === 100) {
        resultClass = "result-full";
    }

    return <>
        <h3>Итого:</h3>
        <progress className="results-bar" max={quiz.length} value={correct} />
        <h3 className={`results-text ${resultClass}`}>
            {correctStr}
        </h3>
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