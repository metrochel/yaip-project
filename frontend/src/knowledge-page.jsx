import { useState, useEffect } from "react";
import { Spacer, Spinner } from './util/common';
import Search from "./util/knowledgesearch";
import { getDisciplines, renderDisciplines } from './scripts/loaddisciplines';

export default function KnowledgeApp() {
    const [disciplines, setDisciplines] = useState(undefined);

    useEffect(() => {
        async function knowledgePageInit() {
            setDisciplines(await getDisciplines());
        }
        knowledgePageInit();
    }, []);

    const disciplineFilter = {};

    document.title = "База знаний"

    return <main>
        <h1>База знаний</h1>
        <Search />
        <Spacer />
        <h2>Дисциплины</h2>
        <section id="disciplines">
            {disciplines === undefined ?
                <Spinner />
                :
                renderDisciplines(disciplines, disciplineFilter)
            }
        </section>
    </main>;
}