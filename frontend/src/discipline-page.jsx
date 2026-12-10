import { Spacer, CaptionBtns, Spinner } from './util/common';
import { useState, useEffect } from 'react';
import { getTests, renderTests } from './scripts/loadtests';
import { getFactoids, renderFactoids } from './scripts/loadfactoids';
import { getDisciplines, renderDisciplines } from './scripts/loaddisciplines';
import { Navigate, useNavigate, useParams } from 'react-router-dom';

async function getDisciplineData(id) {
    if (!sessionStorage.getItem("disciplines")) {
        await getDisciplines(null, {});
    }
    const disciplines = JSON.parse(sessionStorage.getItem("disciplines"));
    for (const discipline of disciplines) {
        if (discipline.id == id)
            return discipline;
    }

    return undefined;
}

function KnowledgeHeader({ disciplineId }) {
    const nav = useNavigate();
    return (
    <div className="caption">
        <h2>Знания</h2>
        <CaptionBtns 
            addOnClick={() => nav(`/create-factoid`, { state: {discipline: disciplineId} })}
            />
    </div>
    );
}

function TestsHeader({ disciplineId }) {
    const nav = useNavigate();
    return (
    <div className="caption">
        <h2>Предстоящие тесты</h2>
        <CaptionBtns
            addOnClick={() => nav(`/create-test`, { state: {discipline: disciplineId} })} />
    </div>
    );
}

export default function DiscipineApp() {
    const params = useParams();
    const disciplineId = params.id;

    const [discipline, setDiscipline] = useState({
        name: "Загрузка...",
        id: disciplineId
    });
    const [tests, setTests] = useState(undefined);
    const [factoids, setFactoids] = useState(undefined);

    const testsFilter = {
        dueOnly: true,
        discipline: disciplineId
    };

    if (!disciplineId) {
        return <Navigate to="/not-found" replace={true} />;
    }

    useEffect(() => {
        async function discipPageInit() {
            setDiscipline(await getDisciplineData(disciplineId));
            setTests(await getTests());
            setFactoids(await getFactoids(disciplineId));
        }
        discipPageInit();
    }, []);

    document.title = discipline.name;

    return <main>
        <h1>{discipline.name}</h1>
        <Spacer />
        <KnowledgeHeader disciplineId={disciplineId} />
        <section id="factoids">
            {factoids === undefined ?
                <Spinner />
                :
                renderFactoids(factoids)
            }
        </section>
        <Spacer />
        <TestsHeader disciplineId={discipline.id} />
        <section id="tests">
            {tests === undefined ?
                <Spinner />
                :
                renderTests(tests, testsFilter)
            }
        </section>
    </main>;
}