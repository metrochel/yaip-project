import { Spacer, Spinner } from "./util/common";
import { useState, useEffect } from "react";
import generateQuiz from "./scripts/generatequiz";
import getTest from "./scripts/gettestdata";
import { Question } from "./util/quizcards";
import { Navigate, useNavigate, useSearchParams } from "react-router-dom";

async function getTestData(id) {
    if (sessionStorage.currentTest && JSON.parse(sessionStorage.currentTest).id === id) {
        return JSON.parse(sessionStorage.currentTest);
    }

    const testData = await getTest(id);
    sessionStorage.currentTest = JSON.stringify(testData);
    return testData;
}

function onQuizComplete(navigate, userResults) {
    navigate(`/quiz-complete`, { state: userResults });
}

export default function QuizApp() {
    const [question, setQuestion] = useState(0);

    const [searchParams, setSearchParams] = useSearchParams();
    const navigate = useNavigate();

    const testId = searchParams.get("id");
    const questionsCnt = searchParams.get("questions");
    const [testData, setTestData] = useState(undefined);
    const [quiz, setQuiz] = useState(undefined);
    const [userResults, setUserResults] = useState([]);

    if (!testId) {
        return <Navigate to="/not-found" replace={true} />
    }

    useEffect(() => {
        async function quizPageInit() {
            const data = await getTestData(testId);
            if (!data) return; 

            const _quiz = generateQuiz(data, questionsCnt);
            setQuiz(_quiz);
            setTestData(data);
            sessionStorage.quiz = JSON.stringify(_quiz);
        }
        quizPageInit();
    }, []);

    function onAnswer(ans) {
        console.log(ans, question, quiz.length);
        const newUserResults = [...userResults, ans];
        setUserResults(newUserResults); 
        if (question === quiz.length - 1) {
            onQuizComplete(navigate, newUserResults);
        } else
            setQuestion((q) => q + 1);
    }

    if (testData === undefined) {
        return <main>
            <h1>Загрузка...</h1>
            <Spinner />
        </main>;
    }

    document.title = `${testData.name} | Вопрос ${question + 1} из ${questionsCnt}`;

    return <main>
        <h1>Вопрос {question + 1}</h1>
        <Spacer />
        <Question question={question} onAnswer={onAnswer} quiz={quiz} />
    </main>;
}