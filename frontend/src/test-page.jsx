import { useRef, useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { Spacer, CloseBtn, Spinner } from "./util/common";
import getTest from "./scripts/gettestdata";
import { dateToStr, signedDaysStr } from "./util/commonfuncs";
import { FactoidCard } from "./util/factoidcards";
import './style/teststyle.css';
import { SliderInputControl } from "./util/formcontrols";
import Markdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

async function getTestData(id) {
    if (sessionStorage.currentTest && JSON.parse(sessionStorage.currentTest).id === id) {
        return JSON.parse(sessionStorage.currentTest);
    }

    const testData = await getTest(id);
    sessionStorage.currentTest = JSON.stringify(testData);
    return testData;
}

function constructQuestions(questions) {
    if (!questions) return <Spinner />;

    const questionsCards = questions.map((question, idx) => <li key={idx}>
        <Markdown 
            remarkPlugins={[remarkMath]} 
            rehypePlugins={[rehypeKatex]}
            allowedElements={['span', 'p', 'em']}>{question.question}</Markdown>
    </li>);

    return <ol>{questionsCards}</ol>;
}

function generateQuiz(testData, navigate) {
    const testId = testData.id;
    const questionsCnt = document.getElementById("questions-cnt").value;

    navigate(`/quiz?id=${testId}&questions=${questionsCnt}`)
}

function GenerateQuizPopup({ref, testData}) {
    const navigate = useNavigate();

    if (!testData.questions) return <></>;

    function close() {
        ref.current.classList.remove('open');
    }

    return <div className="popup" ref={ref}>
        <div className="popup-block">
            <form onSubmit={(e) => {e.preventDefault(); generateQuiz(testData, navigate);}}>
                <caption>
                    <strong>Подготовка к тесту</strong>
                    <CloseBtn onClose={close} />
                </caption>
                <SliderInputControl id="questions-cnt" label="Количество вопросов" min={1} max={testData.questions.length} />
                <button>Начать</button>
            </form>
        </div>
    </div>;
}

function TestButtons({popupRef}) {
    function open() {
        popupRef.current.classList.add("open");
    }

    return <div className="test-buttons">
        <button onClick={open}>Подготовиться</button>
        <button>Скачать файл подготовки</button>
    </div>;
}

export default function TestApp() {
    const popupRef = useRef(null);
    const [testData, setTestData] = useState(undefined);

    const params = useParams();
    const id = params.id;

    useEffect(() => {
        async function testPageInit() {
            setTestData(await getTestData(id));
        }
        testPageInit();
    }, []);

    if (!testData) {
        return <main>
            <h1>Загрузка...</h1>
            <Spinner />
        </main>;
    }

    document.title = testData.name;

    return <>
        <GenerateQuizPopup ref={popupRef} testData={testData} />
        <main>
            <h1>{testData.name}</h1>
            <h3>{testData.discipline}</h3>
            <p>{dateToStr(testData.due)} ({signedDaysStr(testData.due)})</p>
            <Spacer />
            <TestButtons popupRef={popupRef} />
            <Spacer />

            <h3>Вопросы</h3>
            {constructQuestions(testData.questions)}
        </main>
    </>;
}