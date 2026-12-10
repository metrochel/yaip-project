import { Spacer, Spinner, CaptionBtns } from "./util/common";
import { useEffect, useState } from 'react';
import { getTests, renderTests } from "./scripts/loadtests";

import { useNavigate } from "react-router-dom";
import { getDisciplines, renderDisciplines } from "./scripts/loaddisciplines";

export function TestsHeader() {
    const navigate = useNavigate();

    return (
        <div className="caption">
            <h1>Тесты</h1>
            <CaptionBtns 
                addOnClick={() => navigate("/create-test")}/>
        </div>
    );
}

export function DisciplinesHeader() {
    const navigate = useNavigate();

    return (
        <div className="caption">
            <h1>База знаний</h1>
            <CaptionBtns addOnClick={() => navigate("/create-discipline")} />
        </div>
    );
}

export default function MainApp() {
    const [tests, setTests] = useState(undefined);
    const [disciplines, setDisciplines] = useState(undefined);

    const testsFilter = {
        allowedEdit: true,
        dueOnly: true,
    };
    const disciplinesFilter = {};

    useEffect(() => {
        async function indexInit() {
            setTests(await getTests());
            setDisciplines(await getDisciplines());
        }
        indexInit();
    }, []);

    document.title = "Имя проекта";

    return <main>
        <TestsHeader/>
        <section id="tests">
            {tests === undefined ? 
                <Spinner />
                :
                renderTests(tests, testsFilter)
            }
        </section>
        <Spacer />
        <DisciplinesHeader />
        <section id="disciplines">
            {disciplines === undefined ? 
                <Spinner />
                :
                renderDisciplines(disciplines, disciplinesFilter)
            }
        </section>
    </main>;
}