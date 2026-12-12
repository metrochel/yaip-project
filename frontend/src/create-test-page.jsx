import { useState, useEffect } from "react";
import { Spacer, Spinner } from "./util/common";
import { DateInputControl, NumberInputControl, SelectionControl, SubmitBtnControl, TextInputControl } from "./util/formcontrols"; 
import QuestionCard from "./util/questioncards";
import './style/addteststyle.css';
import './style/cardstyle.css';
import { getDisciplines } from "./scripts/loaddisciplines";
import createTest from "./scripts/createtest";
import { useLocation, useNavigate } from "react-router-dom";

async function onFormSubmit(questions, navigate) {
    const name = document.getElementById("name").value;
    const discipline = Number.parseInt(document.getElementById("discipline").value);
    const due = document.getElementById("due").value;
    const maxGrade = Number.parseInt(document.getElementById("maxGrade").value);

    let uniqueQs = [];
    for (const question of questions) {
        if (!uniqueQs.includes(question)) {
            uniqueQs.push(question);
        }
    }

    const stringifiedQs = uniqueQs.map((q) => {
        if (typeof(q) === typeof([])) {
            return `{${q}}`;
        }
        if (typeof(q) === typeof(0)) {
            return `${q}`;
        }
    });
    
    const questionIdsStr = stringifiedQs.join(";");
    
    const id = await createTest(name, discipline, due, maxGrade, questionIdsStr);
    navigate(`/test/${id}`);
}

function AddQuestionsBtn({click}) {
    return <button type="button" className="add-test-btn" onClick={click}>Добавить вопрос</button>
}

function Questions({ onAdd, onChange, onRemove }) {
    const [questions, setQuestions] = useState([]);

    function removeQuestionCard(idx) {
        onRemove(idx);
        setQuestions(q => [...(q.slice(0, idx)), ...(q.slice(idx + 1))]);
    }

    function addQuestionCard() {
        onAdd();
        const idx = questions.length;
        setQuestions([...questions, <QuestionCard key={idx} idx={idx}
            onChange={(val) => onChange(idx, val)}
            onRemove={removeQuestionCard}/>]);
    }

    return <>
        <section>
            {questions}
        </section>
        <AddQuestionsBtn click={addQuestionCard} />
    </>;
}

export default function CreateTestApp() {
    const nav = useNavigate();
    const loc = useLocation();
    
    const preselectId = loc.state ? loc.state.disciplineId : undefined;

    const [questions, setQuestions] = useState([]);
    const [selection, setSelection] = useState(undefined);

    useEffect(() => {
        async function createTestPageInit() {
            setSelection((await getDisciplines())
                .map((discipline) => { return {name: discipline.id, displayName: discipline.name}; }));
        }
        createTestPageInit();
    }, []);

    if (selection === undefined) {
        return <main>
            <h1>Загрузка...</h1>
            <Spinner />
        </main>
    }

    document.title = "Создать тест";

    console.log(questions);

    return <main>
        <h1>Создать тест</h1>
        <form onSubmit={(e) => {e.preventDefault(); onFormSubmit(questions, nav);}}>
            <TextInputControl id="name" label="Имя теста" required={true}/>
            <SelectionControl id="discipline" label="Дисциплина" 
                selection={selection === undefined ? ["Загрузка..."] : selection} 
                preselected={preselectId} />
            <DateInputControl id="due" label="Дата теста" required={true} />
            <NumberInputControl id="maxGrade" label="Максимальный балл" required={true} min={1} max={100} />
            <Spacer />
                <h2>Вопросы теста</h2>
            <Questions 
                onChange={(idx, value) => {
                    setQuestions(q => [...(q.slice(0, idx)), value, ...(q.slice(idx + 1))]); 
                }}
                onAdd={() => {
                    setQuestions(q => [...q, null]); 
                }}
                onRemove={(idx) => {
                    setQuestions(q => [...(q.slice(0, idx)), ...(q.slice(idx + 1))]);
                }}
                />
            <SubmitBtnControl />
        </form>
    </main>;
}